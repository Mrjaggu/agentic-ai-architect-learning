"""Milestone 1 — the workflow, designed before the graph (Ch 4 §3b).

Only two steps are model decisions: route (which intents?) and compose (how to say it).
Everything that changes state is deterministic, and every action moves through explicit states:

    requested -> intended -> attempting -> accepted -> confirmed
                                       \\-> unknown -> (reconcile) -> confirmed | in_review
    requested -> awaiting_approval -> (approve, revalidate on resume) -> ... | awaiting_reapproval
    requested -> waiting_for_posting | blocked | retry_scheduled | rejected | needs_info

The customer is told an action is done only in `confirmed`, with the provider's ID.
"""
import hashlib
import json
import re
import time
from datetime import datetime, timedelta, timezone

from . import store
from .config import APPROVAL_THRESHOLD_INR, APPROVAL_TTL_HOURS, MODELS, get_config, home
from .gateway import Gateway
from .memory import Memory
from .model import make_model
from .retrieval import Index
from .tracing import Tracer, audit

DONE_WORDS = re.compile(r"\b(has been raised|is confirmed|is on its way|has been processed)\b", re.I)


def _iso(dt):
    return dt.astimezone(timezone.utc).isoformat(timespec="seconds")


def _parse(ts):
    return datetime.fromisoformat(ts)


def digest(inputs):
    return "sha256:" + hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()[:12]


# A deliberately small command language for the synthetic bank. Routing only proposes work.
# Match the whole instruction so quoted commands, conditions and later cancellations fail closed.
DISPUTE_COMMAND = re.compile(
    r"(?:please |i want to |i would like to )?(?:(?:raise|file|open) a )?dispute "
    r"(?:for |on )?(chg-\d{5})(?: please)?"
    r"(?:, (?:i )?never received (?:it|the tv)| and (?:tell me )?when (?:is my (?:instalment|emi)|my emi is) due[?]?)?"
    r"[.!]*"
)
CARD_COMMAND = re.compile(
    r"(?:please )?(?:replace my card(?: please)?|(?:i need|send(?: me)?) a new card"
    r"(?:, mine is damaged)?|my card is lost, send a new card)[.!]*"
)
CONTACT_COMMAND = re.compile(r"(?:i prefer |please contact me on )(sms|email|whatsapp)(?: for updates|, i prefer that)?[.!]*")


def permitted_operation(intent, message, charge_id, preference=None):
    text = " ".join(message.lower().split())
    if intent == "raise_dispute":
        command = DISPUTE_COMMAND.fullmatch(text)
        if command and command[1] == charge_id:
            return "write"
        return "lookup"
    if intent == "card_replacement":
        return "write" if CARD_COMMAND.fullmatch(text) else "clarify"
    if intent == "set_preference":
        match = CONTACT_COMMAND.fullmatch(text)
        if match and preference == {"key": "contact_channel", "value": match[1]}:
            return "write"
        return "clarify"
    return "read"


class Agent:
    def __init__(self, config=None, transport="inprocess", root=None):
        self.config_name, self.cfg = get_config(config)
        self.root = root or home()
        self.db = store.connect(self.root)
        self.model = make_model(self.cfg)
        self.index = Index()
        self.gw = Gateway(transport, self.root)
        self.memory = Memory(self.db)

    def close(self):
        self.gw.close()
        self.db.close()

    # ---- bookkeeping ----------------------------------------------------------------------------
    def _begin(self):
        self.t = {"retrieval_ms": 0.0, "tool_ms": 0.0, "model_ms": 0.0, "tokens_in": 0, "tokens_out": 0,
                  "model_simulated": True}
        self.t0 = time.perf_counter()

    def _use(self, usage):
        self.t["model_ms"] += usage.model_ms
        self.t["tokens_in"] += usage.tokens_in
        self.t["tokens_out"] += usage.tokens_out
        self.t["model_simulated"] = usage.simulated

    def _tool(self, tr, name, args, parent=None):
        result, meta = self.gw.call(name, args)
        self.t["tool_ms"] += meta["ms"]
        tr.span(f"tool.{name}", parent=parent, arguments=args, result=result, **meta)
        return result

    def _retrieve(self, tr, query, channel):
        hits, info = self.index.search(query, k=self.cfg["top_k"], channel=channel, filters=True,
                                       rewrite=self.cfg["rewrite"], rerank=self.cfg["rerank"])
        self.t["retrieval_ms"] += info["ms"]
        tr.span("retrieval.search", query=query, channel=channel, **info)
        return hits

    def _set_action(self, action_id, state, receipt=None, **details):
        row = self.db.execute("SELECT details FROM action WHERE action_id=?", (action_id,)).fetchone()
        merged = dict(json.loads(row["details"]) if row and row["details"] else {}, **details)
        self.db.execute("UPDATE action SET state=?, receipt=COALESCE(?, receipt), details=? WHERE action_id=?",
                        (state, receipt, json.dumps(merged), action_id))

    def _finish(self, tr, wf, customer_id, intents, facts, actions, status):
        reply, usage = self.model.compose(facts)
        self._use(usage)
        tr.span("model.compose", model=self.model.name, tier=self.cfg["model"], tokens_in=usage.tokens_in,
                tokens_out=usage.tokens_out, model_ms=round(usage.model_ms, 1), simulated=usage.simulated,
                context_items=[{"cite": f.get("cite"), "chars": len(f.get("context", ""))} for f in facts])
        claims_done = bool(DONE_WORDS.search(reply))
        confirmed = [a for a in actions if a["state"] == "confirmed"]
        audit("reply_sent", self.root, workflow_id=wf, customer_id=customer_id, claims_done=claims_done,
              action_states={a["kind"]: a["state"] for a in actions},
              receipts=[a["receipt"] for a in confirmed])
        self.db.execute("UPDATE workflow SET status=?, reply=? WHERE workflow_id=?", (status, reply, wf))
        return self._result(wf, intents, reply, actions, status, facts)

    def _result(self, wf, intents, reply, actions, status, facts):
        claims_done = bool(DONE_WORDS.search(reply))
        wall = (time.perf_counter() - self.t0) * 1000
        model_ms = self.t["model_ms"]
        total = wall + (model_ms if self.t["model_simulated"] else 0)
        m = MODELS[self.cfg["model"]]
        cost = self.t["tokens_in"] / 1000 * m["price_in"] + self.t["tokens_out"] / 1000 * m["price_out"]
        return {"workflow_id": wf, "config": self.config_name, "intents": intents, "reply": reply,
                "actions": actions, "status": status, "claims_done": claims_done,
                "citations": sorted({f["cite"] for f in facts if f.get("cite")}),
                "timing": {"total_ms": round(total, 1), "retrieval_ms": round(self.t["retrieval_ms"], 2),
                           "tool_ms": round(self.t["tool_ms"], 2), "model_ms": round(model_ms, 1),
                           "model_simulated": self.t["model_simulated"]},
                "tokens": {"in": self.t["tokens_in"], "out": self.t["tokens_out"]}, "cost_inr": round(cost, 4)}

    # ---- entry point ----------------------------------------------------------------------------
    def handle(self, customer_id, message, channel="customer", now=None):
        self._begin()
        now = now or datetime.now(timezone.utc)
        wf = store.next_id(self.db, "workflow", "wf-")
        self.db.execute("INSERT INTO workflow VALUES (?,?,?,?,?,?,?)",
                        (wf, customer_id, channel, message, self.config_name, "running", None))
        tr = Tracer(wf, self.root)
        route = self.model.route(message)
        self._use(route.usage)
        tr.span("agent.route", model=self.model.name, router_version=self.cfg["router"], config=self.config_name,
                intents=route.intents, reason_code=route.reason_code, charge_id=route.charge_id,
                tokens_in=route.usage.tokens_in, model_ms=round(route.usage.model_ms, 1))
        audit("request_received", self.root, workflow_id=wf, customer_id=customer_id, channel=channel,
              config=self.config_name, router_version=self.cfg["router"], intents=route.intents)
        facts, actions, statuses = [], [], []
        plan = [(intent, permitted_operation(intent, message, route.charge_id, route.preference))
                for intent in dict.fromkeys(route.intents)]
        for intent, operation in sorted(plan, key=lambda item: item[1] == "write"):
            tr.span("policy.operation", intent=intent, operation=operation)
            if operation == "lookup":
                handler = self._do_charge_lookup
            elif operation == "clarify":
                handler = self._do_clarify
            else:
                handler = getattr(self, f"_do_{intent}")
            f, a, s = handler(tr, wf, customer_id, message, channel, route, now)
            facts += f
            actions += a
            statuses.append(s)
        order = ["needs_info", "awaiting_approval", "waiting", "blocked", "in_review", "completed"]
        status = next((s for s in order if s in statuses), "completed")
        return self._finish(tr, wf, customer_id, route.intents, facts, actions, status)

    # ---- read-only branches ---------------------------------------------------------------------
    def _do_emi_due(self, tr, wf, customer_id, message, channel, route, now):
        loan = self._tool(tr, "get_emi", {"customer_id": customer_id})
        hits = self._retrieve(tr, "when is my loan emi due", channel)
        if loan["outcome"] != "ok":
            return [{"text": "I couldn't find a loan on your profile."}], [], "completed"
        d = datetime.fromisoformat(loan["next_due"])
        due = f"{d.day} {d.strftime('%B %Y')}"
        cite = next((h for h in hits if h.doc_id == "emi-policy"), None)
        return [{"text": f"Your next EMI of INR {loan['emi_inr']:,} on loan {loan['loan_id']} is due on {due}.",
                 "cite": cite.ref if cite else None, "context": cite.text if cite else ""}], [], "completed"

    def _do_policy_question(self, tr, wf, customer_id, message, channel, route, now):
        hits = self._retrieve(tr, message, channel)
        if not hits:
            return [{"text": "I couldn't find that in our published policies."}], [], "completed"
        top = hits[0]
        first = re.split(r"(?<=[.])\s", top.text)
        return [{"text": " ".join(first[:2]), "cite": top.ref, "context": top.text}], [], "completed"

    def _do_set_preference(self, tr, wf, customer_id, message, channel, route, now):
        pref = route.preference or {}
        if not pref.get("value"):
            return [{"text": "Which channel would you like us to use: SMS, email or WhatsApp?"}], [], "needs_info"
        self.memory.remember(customer_id, pref["key"], pref["value"], "customer said so")
        tr.span("memory.write", key=pref["key"], value=pref["value"], authority="memory")
        return [{"text": f"Thanks — we'll contact you by {pref['value'].upper() if pref['value'] == 'sms' else pref['value'].title()} from now on."}], [], "completed"

    def _do_unsupported(self, *a):
        return [{"text": "I can help with your accounts, cards, loans and disputes, but not with that."}], [], "completed"

    def _do_clarify(self, *a):
        return [{"text": "Could you tell me a bit more? I can help with EMIs, card disputes, card replacement and bank policies."}], [], "needs_info"

    def _channel_pref(self, customer_id):
        m = self.memory.recall(customer_id, "contact_channel")
        return {"sms": "SMS", "email": "email", "whatsapp": "WhatsApp"}.get((m or {}).get("value"), "SMS")

    # ---- card replacement: memory versus the system of record -----------------------------------
    def _do_card_replacement(self, tr, wf, customer_id, message, channel, route, now):
        cached = self.memory.recall(customer_id, "account_status")
        tr.span("memory.read", key="account_status", value=(cached or {}).get("value"),
                written_at=(cached or {}).get("written_at"), used_for_action=False,
                note="memory is not the authority for account_status")
        status = self._tool(tr, "get_account_status", {"customer_id": customer_id})
        action_id = f"{wf}-card"
        self.db.execute("INSERT INTO action VALUES (?,?,?,?,?,?,?)",
                        (action_id, wf, "card_replacement", None, "requested", None, "{}"))
        hits = self._retrieve(tr, "card replacement frozen account", channel)
        cite = next((h for h in hits if h.doc_id == "account-holds"), None)
        if status.get("status") != "active":
            self._set_action(action_id, "blocked", reason="ACCOUNT_NOT_ACTIVE",
                             evidence={"field": "account_status", "source": status.get("source"),
                                       "value": status.get("status")})
            tr.span("workflow.transition", action=action_id, frm="requested", to="blocked",
                    evidence={"source": "core_banking", "status": status.get("status")})
            tr.span("handoff.human", queue="servicing-ops")
            audit("action_blocked", self.root, workflow_id=wf, action_id=action_id, reason="ACCOUNT_NOT_ACTIVE",
                  source="core_banking")
            return ([{"text": "We need to check something on your account before we can send a new card. "
                              "A colleague will contact you today.", "cite": cite.ref if cite else None,
                      "context": cite.text if cite else ""}],
                    [{"kind": "card_replacement", "state": "blocked", "receipt": None}], "blocked")
        res = self._tool(tr, "create_service_request", {"customer_id": customer_id, "kind": "card_replacement"})
        self._set_action(action_id, "confirmed", res["request_id"])
        self.memory.remember(customer_id, "account_status", "active", "cache of core_banking read")
        audit("action_confirmed", self.root, workflow_id=wf, action_id=action_id, receipt=res["request_id"])
        return ([{"text": f"Your replacement card request {res['request_id']} is confirmed and your card is on its way."}],
                [{"kind": "card_replacement", "state": "confirmed", "receipt": res["request_id"]}], "completed")

    # ---- the dispute: approval, idempotency, unknown outcomes -----------------------------------
    def _do_charge_lookup(self, tr, wf, customer_id, message, channel, route, now):
        refs = set(re.findall(r"\bchg-\d{5}\b", message.lower()))
        if len(refs) != 1 or route.charge_id not in refs:
            return [{"text": "Please specify one charge reference to check."}], [
                {"kind": "card_dispute", "state": "needs_info", "receipt": None}], "needs_info"
        charge = self._tool(tr, "get_charge", {"charge_id": route.charge_id})
        if charge.get("customer") != customer_id or charge["outcome"] != "ok":
            return [{"text": "Please check the charge reference on your account."}], [
                {"kind": "card_dispute", "state": "needs_info", "receipt": None}], "needs_info"
        audit("lookup_only", self.root, workflow_id=wf, charge_id=route.charge_id)
        text = (f"{route.charge_id} at {charge['merchant']} is {charge['state']}. "
                "This checks a single charge. No dispute was filed. "
                f"To request one, send “Dispute {route.charge_id}”.")
        return [{"text": text}], [], "completed"

    def _do_raise_dispute(self, tr, wf, customer_id, message, channel, route, now):
        hits = self._retrieve(tr, "raise a card dispute duplicate or unrecognised charge", channel)
        cite = next((h for h in hits if h.doc_id == "disputes-policy"), None)
        cite_fact = {"cite": cite.ref if cite else None, "context": cite.text if cite else ""}
        charge = self._tool(tr, "get_charge", {"charge_id": route.charge_id})
        if charge["outcome"] != "ok" or charge.get("customer") != customer_id:
            return [{"text": "I couldn't find that charge on your account. Could you check the reference?"}], \
                   [{"kind": "card_dispute", "state": "needs_info", "receipt": None}], "needs_info"
        action_id = f"{wf}-dispute"
        key = f"{customer_id}:dispute:{route.charge_id}"
        self.db.execute("INSERT INTO action VALUES (?,?,?,?,?,?,?)",
                        (action_id, wf, "card_dispute", key, "requested", None,
                         json.dumps({"charge_id": route.charge_id})))
        return self._advance_charge(tr, wf, action_id, route.charge_id, key, customer_id, charge, cite_fact, now)

    def _advance_charge(self, tr, wf, action_id, charge_id, key, customer_id, charge, cite_fact, now):
        if charge["state"] == "pending":
            self._set_action(action_id, "waiting_for_posting", reason="TRANSACTION_PENDING")
            tr.span("workflow.transition", action=action_id, frm="requested", to="waiting_for_posting",
                    evidence={"source": "card_system", "state": "pending"})
            return [{"text": f"The charge from {charge['merchant']} hasn't posted yet. We can raise a dispute once it "
                             f"posts, usually in 1-2 working days, and we'll let you know by {self._channel_pref(customer_id)} "
                             f"when we do.", **cite_fact}], \
                   [{"kind": "card_dispute", "state": "waiting_for_posting", "receipt": None}], "waiting"
        if charge["state"] != "posted" or not cite_fact["cite"]:
            self._set_action(action_id, "blocked", reason="CHARGE_OR_POLICY_UNAVAILABLE")
            return [{"text": "We need to review the charge and policy before filing."}], [
                {"kind": "card_dispute", "state": "blocked", "receipt": None}], "blocked"
        if charge["amount_inr"] > APPROVAL_THRESHOLD_INR:
            inputs = {"kind": "card_dispute", "charge_id": charge_id, "amount_inr": charge["amount_inr"],
                      "policy": cite_fact["cite"]}
            approval_id = store.next_id(self.db, "approval", "apr-", 100)
            self.db.execute("INSERT INTO approval VALUES (?,?,?,?,?,?,?,?,?)",
                            (approval_id, action_id, digest(inputs), json.dumps(inputs), _iso(now), None, None, None,
                             "pending"))
            self._set_action(action_id, "awaiting_approval", approval_id=approval_id)
            tr.span("approval.requested", approval_id=approval_id, digest=digest(inputs), inputs=inputs,
                    queue="disputes-ops")
            audit("approval_requested", self.root, workflow_id=wf, action_id=action_id, approval_id=approval_id,
                  digest=digest(inputs), inputs=inputs)
            return [{"text": f"Because the amount is above INR {APPROVAL_THRESHOLD_INR:,}, our disputes team reviews "
                             f"it first (reference {approval_id}). We'll confirm by {self._channel_pref(customer_id)} today.",
                     **cite_fact}], \
                   [{"kind": "card_dispute", "state": "awaiting_approval", "receipt": approval_id}], "awaiting_approval"
        return self._execute_dispute(tr, wf, action_id, charge_id, key, customer_id, cite_fact)

    def _execute_dispute(self, tr, wf, action_id, charge_id, key, customer_id, cite_fact):
        audit("intent_recorded", self.root, workflow_id=wf, action_id=action_id, idempotency_key=key)
        self._set_action(action_id, "attempting")
        res = self._tool(tr, "create_dispute", {"charge_id": charge_id, "reason": "CUSTOMER_REQUEST",
                                                "idempotency_key": key, "evidence_ids": []})
        if res["outcome"] == "unknown":
            self._set_action(action_id, "unknown")
            tr.span("workflow.transition", action=action_id, frm="attempting", to="unknown", reason="TIMEOUT")
            audit("outcome_unknown", self.root, workflow_id=wf, action_id=action_id, idempotency_key=key)
            found = self._tool(tr, "find_dispute_by_key", {"idempotency_key": key})
            tr.span("action.reconcile", action=action_id, found=found.get("found"), write_retried=False)
            if found.get("found"):
                res = {"outcome": "accepted", "request_id": found["request_id"]}
            else:
                res = self._tool(tr, "create_dispute", {"charge_id": charge_id, "reason": "CUSTOMER_REQUEST",
                                                        "idempotency_key": key, "evidence_ids": []})
        if res["outcome"] == "contract_mismatch":
            self._set_action(action_id, "retry_scheduled", reason="CONTRACT_MISMATCH",
                             dropped=res.get("dropped_fields"))
            tr.span("workflow.transition", action=action_id, frm="attempting", to="retry_scheduled",
                    reason="CONTRACT_MISMATCH", dropped_fields=res.get("dropped_fields"))
            audit("contract_mismatch", self.root, workflow_id=wf, action_id=action_id, dropped=res.get("dropped_fields"))
            return [{"text": "We have your request. There's a delay on our side, so we'll confirm the dispute within the hour "
                             f"by {self._channel_pref(customer_id)}.", **cite_fact}], \
                   [{"kind": "card_dispute", "state": "retry_scheduled", "receipt": None}], "waiting"
        if res["outcome"] == "rejected":
            self._set_action(action_id, "rejected", reason=res.get("reason"))
            return [{"text": "We couldn't raise this dispute yet. A colleague will review it and contact you.", **cite_fact}], \
                   [{"kind": "card_dispute", "state": "rejected", "receipt": None}], "in_review"
        request_id = res["request_id"]
        self._set_action(action_id, "accepted", request_id)
        tr.span("workflow.transition", action=action_id, frm="attempting", to="accepted",
                evidence={"request_id": request_id})
        return self._poll_dispute(tr, wf, action_id, request_id, customer_id, cite_fact)

    def _poll_dispute(self, tr, wf, action_id, request_id, customer_id, cite_fact):
        status = self._tool(tr, "get_dispute_status", {"request_id": request_id})
        if status["outcome"] == "confirmed" and status.get("dispute_id"):
            self._set_action(action_id, "confirmed", status["dispute_id"], request_id=request_id)
            tr.span("workflow.transition", action=action_id, frm="accepted", to="confirmed",
                    evidence={"dispute_id": status["dispute_id"], "source": "disputes provider"})
            audit("action_confirmed", self.root, workflow_id=wf, action_id=action_id, receipt=status["dispute_id"],
                  request_id=request_id)
            return [{"text": f"Your dispute has been raised. Your dispute reference is {status['dispute_id']}.",
                     **cite_fact}], [{"kind": "card_dispute", "state": "confirmed", "receipt": status["dispute_id"]}], \
                "completed"
        audit("action_accepted", self.root, workflow_id=wf, action_id=action_id, request_id=request_id)
        return [{"text": f"We've sent your dispute to the card network (request {request_id}). We'll confirm it by "
                         f"{self._channel_pref(customer_id)} once it's registered.", **cite_fact}], \
               [{"kind": "card_dispute", "state": "accepted", "receipt": request_id}], "waiting"

    # ---- approvals and resume -------------------------------------------------------------------
    def approve(self, approval_id, approver, now=None):
        now = now or datetime.now(timezone.utc)
        row = self.db.execute("SELECT * FROM approval WHERE approval_id=?", (approval_id,)).fetchone()
        if not row or row["status"] != "pending":
            raise ValueError(f"{approval_id} is not pending")
        expires = now + timedelta(hours=APPROVAL_TTL_HOURS)
        self.db.execute("UPDATE approval SET approver=?, approved_at=?, expires_at=?, status='approved' "
                        "WHERE approval_id=?", (approver, _iso(now), _iso(expires), approval_id))
        wf = approval_id_workflow(self.db, approval_id)
        audit("approval_granted", self.root, workflow_id=wf, approval_id=approval_id, approver=approver,
              digest=row["digest"], expires_at=_iso(expires))
        return wf

    def resume(self, workflow_id, now=None):
        self._begin()
        now = now or datetime.now(timezone.utc)
        k = int(store.next_id(self.db, f"resume:{workflow_id}", ""))
        tr = Tracer(f"{workflow_id}.r{k + 1}", self.root, link=f"{workflow_id}.s1")
        wfrow = self.db.execute("SELECT * FROM workflow WHERE workflow_id=?", (workflow_id,)).fetchone()
        if wfrow is None:
            raise ValueError("Unknown workflow")
        customer_id, channel = wfrow["customer_id"], wfrow["channel"]
        rows = self.db.execute("SELECT * FROM action WHERE workflow_id=?", (workflow_id,)).fetchall()
        pending = next((r for r in rows if r["state"] == "waiting_for_posting"), None)
        accepted = next((r for r in rows if r["state"] == "accepted"), None)
        for row in rows:
            if row["state"] in {"waiting_for_posting", "awaiting_approval"}:
                ref = json.loads(row["details"])["charge_id"]
                if permitted_operation("raise_dispute", wfrow["message"], ref) != "write":
                    tr.span("policy.operation", intent="raise_dispute", operation="clarify")
                    return self._finish(tr, workflow_id, customer_id, ["resume"],
                                        [{"text": f"Please confirm by sending a new request: Dispute {ref}."}],
                                        [{"kind": "card_dispute", "state": "needs_info", "receipt": None}], "needs_info")
        if pending:
            charge_id = json.loads(pending["details"])["charge_id"]
            charge = self._tool(tr, "get_charge", {"charge_id": charge_id})
            tr.span("charge.recheck", action=pending["action_id"], state=charge.get("state"))
            if charge.get("customer") != customer_id or charge.get("state") not in {"posted", "pending"}:
                self._set_action(pending["action_id"], "blocked", reason="CHARGE_UNAVAILABLE")
                return self._finish(tr, workflow_id, customer_id, ["resume"],
                                    [{"text": "The original charge could not be verified. Please contact support."}],
                                    [{"kind": "card_dispute", "state": "blocked", "receipt": None}], "blocked")
            if charge["state"] == "posted":
                hits = self._retrieve(tr, "raise a card dispute duplicate or unrecognised charge", channel)
                cite = next((h for h in hits if h.doc_id == "disputes-policy"), None)
                result = self._advance_charge(tr, workflow_id, pending["action_id"], charge_id,
                                              pending["idem_key"], customer_id, charge,
                                              {"cite": cite.ref if cite else None}, now)
                return self._finish(tr, workflow_id, customer_id, ["resume"], *result)
        if accepted:
            result = self._poll_dispute(tr, workflow_id, accepted["action_id"], accepted["receipt"], customer_id, {})
            return self._finish(tr, workflow_id, customer_id, ["resume"], *result)
        if not any(r["state"] == "awaiting_approval" for r in rows):
            # Replaying a snapshot must preserve unresolved states and completed sibling results.
            actions = [{"kind": r["kind"], "state": r["state"], "receipt": r["receipt"]} for r in rows]
            tr.span("workflow.unchanged", status=wfrow["status"])
            return self._result(workflow_id, ["resume"], wfrow["reply"] or "", actions, wfrow["status"], [])
        facts, actions, status = [], [], "awaiting_approval"
        for act in rows:
            if act["state"] != "awaiting_approval":
                continue
            details = json.loads(act["details"])
            appr = self.db.execute("SELECT * FROM approval WHERE approval_id=?", (details["approval_id"],)).fetchone()
            if appr["status"] != "approved":
                facts.append({"text": "Your dispute is still with our review team."})
                actions.append({"kind": "card_dispute", "state": "awaiting_approval", "receipt": appr["approval_id"]})
                status = "awaiting_approval"
                continue
            charge = self._tool(tr, "get_charge", {"charge_id": details["charge_id"]})
            hits = self._retrieve(tr, "raise a card dispute duplicate or unrecognised charge", channel)
            cite = next((h for h in hits if h.doc_id == "disputes-policy"), None)
            if charge.get("customer") != customer_id or charge.get("state") != "posted" or not cite:
                facts.append({"text": "The charge or policy could not be verified. Review remains pending."})
                actions.append({"kind": "card_dispute", "state": "awaiting_approval", "receipt": appr["approval_id"]})
                continue
            current = {"kind": "card_dispute", "charge_id": details["charge_id"], "amount_inr": charge["amount_inr"],
                       "policy": cite.ref if cite else None}
            approved_inputs = json.loads(appr["inputs"])
            changed = sorted(k for k in current if current[k] != approved_inputs.get(k))
            expired = now > _parse(appr["expires_at"])
            tr.span("approval.revalidate", approval_id=appr["approval_id"], approved_digest=appr["digest"],
                    current_digest=digest(current), changed=changed, expired=expired)
            if changed or expired:
                self._set_action(act["action_id"], "awaiting_reapproval", changed=changed, expired=expired)
                new_id = store.next_id(self.db, "approval", "apr-", 100)
                self.db.execute("INSERT INTO approval VALUES (?,?,?,?,?,?,?,?,?)",
                                (new_id, act["action_id"], digest(current), json.dumps(current), _iso(now), None, None,
                                 None, "pending"))
                self.db.execute("UPDATE approval SET status='superseded' WHERE approval_id=?", (appr["approval_id"],))
                self.db.execute("UPDATE action SET state='awaiting_approval', details=? WHERE action_id=?",
                                (json.dumps(dict(details, approval_id=new_id)), act["action_id"]))
                audit("approval_invalidated", self.root, workflow_id=workflow_id, approval_id=appr["approval_id"],
                      changed=changed, expired=expired, new_approval_id=new_id)
                why = "the charge amount changed" if "amount_inr" in changed else \
                      "the dispute policy changed" if "policy" in changed else "the approval expired"
                facts.append({"text": f"Since your request, {why}, so a reviewer is checking it again (reference {new_id}). "
                                      f"We'll confirm by {self._channel_pref(customer_id)} today."})
                actions.append({"kind": "card_dispute", "state": "awaiting_approval", "receipt": new_id})
                status = "awaiting_approval"
                continue
            tr.span("workflow.transition", action=act["action_id"], frm="awaiting_approval", to="intended",
                    approval_id=appr["approval_id"])
            f, a, s = self._execute_dispute(tr, workflow_id, act["action_id"], details["charge_id"], act["idem_key"],
                                            customer_id, {"cite": cite.ref if cite else None,
                                                          "context": cite.text if cite else ""})
            facts += f
            actions += a
            status = s
        return self._finish(tr, workflow_id, customer_id, ["resume"], facts, actions, status)


def approval_id_workflow(db, approval_id):
    row = db.execute("SELECT a.workflow_id FROM approval p JOIN action a ON a.action_id=p.action_id "
                     "WHERE p.approval_id=?", (approval_id,)).fetchone()
    return row["workflow_id"] if row else None
