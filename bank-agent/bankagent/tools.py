"""Milestone 3 — tools with contracts that tell the truth about outcomes (Ch 13 §3c).

Every tool returns a typed outcome, never a bare success: `ok`, `accepted`, `confirmed`,
`rejected` (with a reason, whether it is retryable and the valid next steps) or `unknown`.
Each result says which source answered and which contract version executed.

Faults for Milestone 4 are switched on with BANKAGENT_FAULTS (comma-separated):
  timeout-after-commit  the provider commits the dispute, then the call times out (once)
  version-fallback      disputes-api@2 is unhealthy, so the gateway would route to @1 (see gateway.py)
  provider-slow         the provider accepts the dispute but has not confirmed it yet
"""
import json
import os

from . import store

TOOL_SPECS = {
    "get_account_status": {"description": "Read the account status from core banking (authoritative).",
                           "access": "read", "contract": "core-banking@5",
                           "params": {"customer_id": "string"}},
    "get_emi": {"description": "Read the next EMI due date and amount from the loans system.",
                "access": "read", "contract": "loans-api@3", "params": {"customer_id": "string"}},
    "get_charge": {"description": "Read a card charge from the card system: amount, merchant, posted or pending.",
                   "access": "read", "contract": "cards-api@4", "params": {"charge_id": "string"}},
    "create_dispute": {"description": "Raise a card dispute with the provider. Requires an idempotency key.",
                       "access": "write", "contract": "disputes-api@2",
                       "params": {"charge_id": "string", "reason": "string", "idempotency_key": "string",
                                  "evidence_ids": "array"}},
    "get_dispute_status": {"description": "Read a dispute request's status at the provider.",
                           "access": "read", "contract": "disputes-api@2", "params": {"request_id": "string"}},
    "find_dispute_by_key": {"description": "Look up a dispute at the provider by idempotency key (reconciliation).",
                            "access": "read", "contract": "disputes-api@2", "params": {"idempotency_key": "string"}},
    "create_service_request": {"description": "Create a service request such as a card replacement.",
                               "access": "write", "contract": "servicing-api@2",
                               "params": {"customer_id": "string", "kind": "string"}},
}


class ToolTimeout(Exception):
    pass


class ToolServer:
    """The systems behind the tools. Shared by the MCP server and the in-process transport."""

    def __init__(self, root=None, faults=None):
        self.root = root
        self.db = store.connect(root)
        env = os.environ.get("BANKAGENT_FAULTS", "")
        self.faults = set(faults if faults is not None else [f for f in env.split(",") if f])

    def _once(self, name):
        if name not in self.faults:
            return False
        if self.db.execute("SELECT 1 FROM fault_once WHERE name=?", (name,)).fetchone():
            return False
        self.db.execute("INSERT INTO fault_once VALUES (?)", (name,))
        return True

    def call(self, name, args):
        if name not in TOOL_SPECS:
            return {"outcome": "rejected", "reason": "UNKNOWN_TOOL", "retryable": False, "valid_next": []}
        return getattr(self, name)(**args)

    # ---- reads from the systems of record -------------------------------------------------------
    def get_account_status(self, customer_id):
        c = store.bank(self.root)["customers"].get(customer_id)
        if not c:
            return {"outcome": "rejected", "reason": "NO_SUCH_CUSTOMER", "retryable": False, "valid_next": ["clarify"]}
        return {"outcome": "ok", "status": c["account_status"], "since": c["status_changed_at"],
                "reason_code": c.get("freeze_reason"), "source": "core_banking", "contract": "core-banking@5"}

    def get_emi(self, customer_id):
        loan = store.bank(self.root)["loans"].get(customer_id)
        if not loan:
            return {"outcome": "rejected", "reason": "NO_LOAN", "retryable": False, "valid_next": ["notify_customer"]}
        return {"outcome": "ok", **loan, "source": "loans", "contract": "loans-api@3"}

    def get_charge(self, charge_id):
        ch = store.bank(self.root)["charges"].get(charge_id)
        if not ch:
            return {"outcome": "rejected", "reason": "NO_SUCH_CHARGE", "retryable": False, "valid_next": ["clarify"]}
        return {"outcome": "ok", "charge_id": charge_id, **ch, "source": "card_system", "contract": "cards-api@4"}

    # ---- the disputes provider ------------------------------------------------------------------
    def create_dispute(self, charge_id, reason, idempotency_key, evidence_ids=None, contract="disputes-api@2"):
        executed = contract  # the version the gateway dispatched to
        charge = store.bank(self.root)["charges"].get(charge_id, {})
        if charge.get("state") == "pending":
            return {"outcome": "rejected", "reason": "TRANSACTION_PENDING", "retryable": False,
                    "retry_after": "on_posting_event", "valid_next": ["wait_for_posting", "notify_customer"],
                    "contract": {"requested": contract, "executed": executed}}
        row = self.db.execute("SELECT * FROM provider_dispute WHERE idem_key=?", (idempotency_key,)).fetchone()
        if row:  # the provider deduplicates by key
            return {"outcome": row["status"], "request_id": row["request_id"], "dispute_id": row["dispute_id"],
                    "deduplicated": True, "contract": {"requested": contract, "executed": row["contract_executed"]}}
        request_id = store.next_id(self.db, "provider_request", "req-", 3300)
        kept = [] if executed == "disputes-api@1" else list(evidence_ids or [])
        self.db.execute("INSERT INTO provider_dispute VALUES (?,?,?,?,?,?,?)",
                        (request_id, None, charge_id, idempotency_key, "accepted", json.dumps(kept), executed))
        if self._once("timeout-after-commit"):
            raise ToolTimeout("disputes provider did not answer within 10s")  # but it committed
        return {"outcome": "accepted", "request_id": request_id,
                "contract": {"requested": contract, "executed": executed}}

    def get_dispute_status(self, request_id):
        row = self.db.execute("SELECT * FROM provider_dispute WHERE request_id=?", (request_id,)).fetchone()
        if not row:
            return {"outcome": "rejected", "reason": "NO_SUCH_REQUEST", "retryable": False, "valid_next": []}
        if row["status"] == "accepted" and "provider-slow" not in self.faults:
            dispute_id = store.next_id(self.db, "provider_dispute", "dsp-", 9100)
            self.db.execute("UPDATE provider_dispute SET status='confirmed', dispute_id=? WHERE request_id=?",
                            (dispute_id, request_id))
            row = self.db.execute("SELECT * FROM provider_dispute WHERE request_id=?", (request_id,)).fetchone()
        return {"outcome": row["status"], "request_id": request_id, "dispute_id": row["dispute_id"],
                "evidence_ids": json.loads(row["evidence_ids"]), "contract": {"executed": row["contract_executed"]}}

    def find_dispute_by_key(self, idempotency_key):
        row = self.db.execute("SELECT * FROM provider_dispute WHERE idem_key=?", (idempotency_key,)).fetchone()
        if not row:
            return {"outcome": "ok", "found": False}
        return {"outcome": "ok", "found": True, "request_id": row["request_id"], "status": row["status"],
                "dispute_id": row["dispute_id"]}

    def create_service_request(self, customer_id, kind):
        # Note what this provider does NOT do: check whether the account is frozen. That is the
        # workflow's job, with an authoritative read first (Ch 9 §8b).
        request_id = store.next_id(self.db, "service_request", "sr-", 4400)
        self.db.execute("INSERT INTO service_request VALUES (?,?,?)", (request_id, customer_id, kind))
        return {"outcome": "confirmed", "request_id": request_id, "contract": "servicing-api@2"}
