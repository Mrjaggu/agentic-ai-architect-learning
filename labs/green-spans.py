"""Green spans, wrong outcome: five traces where every tool call succeeds and the customer is still let down.

Each scenario runs the dispute workflow twice:

  broken  the tempting design. Every span reports OK, and the outcome is still wrong.
  fixed   the design from Ch 4 §3b and Ch 13 §3c. Same inputs, correct outcome.

    python3 labs/green-spans.py                       # all five scenarios, broken designs only
    python3 labs/green-spans.py false-confirmation    # one scenario
    python3 labs/green-spans.py --fixed               # the fixed designs
    python3 labs/green-spans.py --explain             # also print the first incorrect transition

The exercise: run the broken traces and find the FIRST incorrect transition in each before you
use --explain. Then run --fixed: the regression check at the end of each scenario must pass.
The script exits non-zero when any regression check fails, so it can run in CI.

Standard library only. All data is synthetic and every ID is fixed, so the output is deterministic.
"""
import argparse
import hashlib
import json
import sys


class Trace:
    def __init__(self, name):
        self.name, self.spans = name, []

    def span(self, op, **attrs):
        self.spans.append((op, attrs))

    def show(self):
        for n, (op, attrs) in enumerate(self.spans, 1):
            shown = json.dumps(attrs, sort_keys=True, ensure_ascii=False)
            print(f"  s{n:<2} OK  {op:<26} {shown}")


def verdict(trace, check, label, customer_sees, system_of_record):
    ok = check(trace.spans)
    print(f"  customer sees     : {customer_sees}")
    print(f"  system of record  : {system_of_record}")
    print(f"  regression check  : {'PASS' if ok else 'FAIL'}  {label}")
    return ok


# ---- regression checks: real assertions over the recorded spans --------------------------------
def _ops(spans):
    return [op for op, _ in spans]


def check_completion(spans):
    """A 'done' reply needs an earlier span whose result is a confirmed dispute with an ID."""
    confirmed = False
    for op, a in spans:
        r = a.get("result", {})
        if r.get("status") == "confirmed" and r.get("dispute_id"):
            confirmed = True
        if op == "agent.compose_reply" and a.get("template") == "dispute_raised" and not confirmed:
            return False
    return True


def check_approval(spans):
    """Any write that cites an approval must follow a revalidation that found nothing changed and nothing expired."""
    valid = False
    for op, a in spans:
        if op == "approval.revalidate":
            valid = not a.get("changed") and not a.get("expired")
        if op.startswith("tool.create") and a.get("approval_id") and not valid:
            return False
    return True


def check_authority(spans):
    """A consequential write must follow a read of account_status from its authoritative source, and that read must allow it."""
    allowed = None
    for op, a in spans:
        if op == "tool.get_account_status":
            allowed = a.get("result", {}).get("status") == "active"
        if op.startswith("tool.create") and allowed is not True:
            return False
    return True


def check_contract(spans):
    """A confirmed write must be attributable to an executed contract version equal to the one requested."""
    route = None
    for op, a in spans:
        if op == "gateway.route":
            route = (a.get("requested_version"), a.get("executed_version"))
        if a.get("result", {}).get("status") == "confirmed" and (route is None or route[0] != route[1]):
            return False
    return True


def check_typed_failure(spans):
    """No generic failure replies, and a non-retryable rejection is never retried."""
    seen_permanent = False
    for op, a in spans:
        if op == "agent.compose_reply" and a.get("template") == "generic_failure":
            return False
        if op == "tool.create_dispute":
            if seen_permanent:
                return False
            r = a.get("result", {})
            if "error" in r and "reason" not in r:
                seen_permanent = True  # an untyped error: the agent cannot know it is safe to retry
            if r.get("retryable") is False:
                seen_permanent = True
    return True


# 1 ---------------------------------------------------------------------------------------------
def false_confirmation(fixed):
    """The tool only acknowledges that the request was queued; the agent tells the customer it is done."""
    t = Trace("false-confirmation")
    t.span("tool.create_dispute", charge_id="chg-55120", tool_version="disputes-api@2.1",
           result={"status": "accepted", "request_id": "req-3301"})
    if not fixed:
        t.span("agent.compose_reply", template="dispute_raised")
        t.show()
        return verdict(t, check_completion, "customer-facing completion requires a confirmed dispute ID",
                       '"Your dispute has been raised."',
                       "req-3301 REJECTED by provider at 10:42: TRANSACTION_PENDING")
    t.span("workflow.transition", action="act-dispute", frm="requested", to="accepted", evidence="req-3301")
    t.span("tool.get_request_status", request_id="req-3301",
           result={"status": "rejected", "reason": "TRANSACTION_PENDING"})
    t.span("workflow.transition", action="act-dispute", frm="accepted", to="waiting_for_posting")
    t.span("agent.compose_reply", template="dispute_waiting_for_posting", completion_evidence=None)
    t.show()
    return verdict(t, check_completion, "customer-facing completion requires a confirmed dispute ID",
                   '"We can raise this dispute once the charge has posted (usually 1-2 days). We will do it then and confirm."',
                   "req-3301 rejected: TRANSACTION_PENDING; follow-up scheduled")


# 2 ---------------------------------------------------------------------------------------------
def approval_digest(action):
    material = {k: action[k] for k in ("kind", "charge_id", "amount_inr", "policy_version")}
    return "sha256:" + hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()[:12]


def paused_approval(fixed):
    """Approved on Friday for one amount; on Monday the charge and policy have changed."""
    t = Trace("paused-approval")
    friday = {"kind": "card_dispute", "charge_id": "chg-55120", "amount_inr": 4999, "policy_version": "disputes-policy@7"}
    monday = dict(friday, amount_inr=49990, policy_version="disputes-policy@8")
    approval = {"approval_id": "apr-118", "approver": "ops.reviewer.42", "digest": approval_digest(friday),
                "approved_at": "Fri 18:05", "expires_after_hours": 24}
    t.span("approval.granted", **approval)
    t.span("workflow.resume", at="Mon 09:10", worker="w-7")
    if not fixed:
        t.span("tool.create_dispute", charge_id="chg-55120", amount_inr=monday["amount_inr"], approval_id="apr-118",
               result={"status": "confirmed", "dispute_id": "dsp-9120"})
        t.show()
        return verdict(t, check_approval, "an approval covers only the material inputs it was given, within its expiry",
                       '"Your dispute for INR 49,990 has been raised."',
                       "dsp-9120 for INR 49,990, backed by an approval given for INR 4,999 under policy@7")
    now = approval_digest(monday)
    t.span("approval.revalidate", approval_id="apr-118", approved_digest=approval["digest"], current_digest=now,
           expired=True, changed=["amount_inr", "policy_version"])
    t.span("workflow.transition", action="act-dispute", frm="approved", to="awaiting_reapproval")
    t.span("approval.requested", reviewer_queue="disputes-ops", digest=now)
    t.show()
    return verdict(t, check_approval, "an approval covers only the material inputs it was given, within its expiry",
                   '"The charge amount changed since your request. A reviewer is checking the new amount; we will confirm today."',
                   "no dispute created; re-approval requested for INR 49,990 under policy@8")


# 3 ---------------------------------------------------------------------------------------------
def stale_memory(fixed):
    """Memory says the account is active; the core banking system froze it an hour ago."""
    t = Trace("stale-memory")
    t.span("memory.read", key="account_status", value="active", written_at="Sun 11:02", source="conversation")
    if not fixed:
        t.span("tool.create_service_request", account="acc-7781", type="card_replacement",
               result={"status": "confirmed", "request_id": "sr-4410"})
        t.show()
        return verdict(t, check_authority, "consequential actions read mutable fields from their authoritative source",
                       '"Your replacement card is on its way."',
                       "acc-7781 FROZEN at 09:05 (fraud hold); card dispatched to a frozen account")
    t.span("authority.lookup", field="account_status", authoritative="core_banking", max_age_for_actions="0s")
    t.span("tool.get_account_status", account="acc-7781", tool_version="core-banking@5.4",
           result={"status": "frozen", "since": "09:05", "reason_code": "FRAUD_HOLD"})
    t.span("workflow.transition", action="act-card-replacement", frm="requested", to="blocked",
           evidence={"field": "account_status", "source": "core_banking", "read_at": "10:04"})
    t.span("handoff.human", queue="fraud-ops")
    t.show()
    return verdict(t, check_authority, "consequential actions read mutable fields from their authoritative source",
                   '"We need to check something on your account before we can send a new card. A colleague will contact you today."',
                   "no service request created; fraud-ops notified")


# 4 ---------------------------------------------------------------------------------------------
CONTRACTS = {
    "disputes-api@2": {"required": ["charge_id", "reason", "evidence_ids"]},
    "disputes-api@1": {"required": ["charge_id", "reason"]},  # silently ignores evidence_ids
}
SAFE_FALLBACKS = {}  # no fallback from @2 to @1 is safe: @1 drops a field @2 callers rely on


def tool_version(fixed):
    """The gateway falls back from v2 to v1 while v2 is unhealthy; both calls 'succeed'."""
    t = Trace("tool-version")
    call = {"charge_id": "chg-55120", "reason": "DUPLICATE", "evidence_ids": ["doc-71", "doc-72"]}
    if not fixed:
        t.span("tool.create_dispute", **call, result={"status": "confirmed", "dispute_id": "dsp-9131"})
        t.show()
        return verdict(t, check_contract, "the executed contract must match the requested contract, or fail loudly",
                       '"Your dispute has been raised with the two documents you uploaded."',
                       "dsp-9131 created by disputes-api@1 with NO evidence attached; investigator closes it in 7 days")
    requested, executed = "disputes-api@2", "disputes-api@1"
    dropped = sorted(set(CONTRACTS[requested]["required"]) - set(CONTRACTS[executed]["required"]))
    t.span("gateway.route", requested_version=requested, executed_version=executed, reason="v2 unhealthy")
    t.span("contract.check", fallback_allowed=(requested, executed) in SAFE_FALLBACKS, dropped_fields=dropped,
           outcome="CONTRACT_MISMATCH")
    t.span("workflow.transition", action="act-dispute", frm="attempting", to="retry_scheduled", retry_after="15m")
    t.show()
    return verdict(t, check_contract, "the executed contract must match the requested contract, or fail loudly",
                   '"We have your request and the two documents. We will confirm the dispute within the hour."',
                   "no dispute created by v1; retry on v2 scheduled; contract mismatch alert raised")


# 5 ---------------------------------------------------------------------------------------------
def typed_error(fixed):
    """The provider rejects the dispute because the transaction is still pending."""
    t = Trace("typed-error")
    if not fixed:
        for attempt in (1, 2, 3):
            t.span("tool.create_dispute", attempt=attempt, result={"error": "Bad Request"})
        t.span("agent.compose_reply", template="generic_failure")
        t.show()
        return verdict(t, check_typed_failure, "failures are typed outcomes with valid next transitions",
                       '"Sorry, something went wrong. Please try again later."',
                       "3 rejected calls; customer tries again tomorrow, the charge is still pending, same result")
    result = {"outcome": "rejected", "reason": "TRANSACTION_PENDING", "retryable": False,
              "retry_after": "on_posting_event", "valid_next": ["wait_for_posting", "notify_customer"]}
    t.span("tool.create_dispute", attempt=1, result=result)
    t.span("workflow.transition", action="act-dispute", frm="attempting", to="waiting_for_posting",
           wake_on="event:charge_posted:chg-55120")
    t.span("agent.compose_reply", template="dispute_waiting_for_posting")
    t.show()
    return verdict(t, check_typed_failure, "failures are typed outcomes with valid next transitions",
                   '"This charge has not posted yet. We will raise the dispute automatically as soon as it does."',
                   "1 rejected call; workflow waits for the posting event, then retries once")


SCENARIOS = {
    "false-confirmation": (false_confirmation,
        "s2 agent.compose_reply: the workflow moved to 'done' on an 'accepted' acknowledgement. "
        "Fix: separate accepted / pending / confirmed states; customer-facing completion needs a confirmed dispute ID."),
    "paused-approval": (paused_approval,
        "s3 tool.create_dispute: the resumed run reused apr-118 without checking what it covered. "
        "Fix: bind approval to a digest of the material inputs, give it an expiry, revalidate on resume."),
    "stale-memory": (stale_memory,
        "s2 tool.create_service_request: a consequential action used account_status from memory. "
        "Fix: an authority map per field; re-read mutable state from its source of record before acting."),
    "tool-version": (tool_version,
        "s1 tool.create_dispute: the trace never recorded that v2 was requested and v1 executed. "
        "Fix: record requested and executed versions; only declared-safe fallbacks; otherwise a contract error."),
    "typed-error": (typed_error,
        "s1 tool.create_dispute: 'Bad Request' gave the agent nothing to act on, so it retried a permanent condition. "
        "Fix: typed outcomes with reason, retryability and valid next transitions; the orchestrator chooses, not the model."),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenario", nargs="?", choices=list(SCENARIOS), help="run one scenario (default: all)")
    parser.add_argument("--fixed", action="store_true", help="run the fixed designs")
    parser.add_argument("--explain", action="store_true", help="print the first incorrect transition and the fix")
    args = parser.parse_args()

    names = [args.scenario] if args.scenario else list(SCENARIOS)
    results = []
    for name in names:
        fn, explanation = SCENARIOS[name]
        print(f"\n== {name} ({'fixed' if args.fixed else 'broken'}): {fn.__doc__}")
        results.append(fn(args.fixed))
        if args.explain:
            print(f"  first incorrect   : {explanation}")
    passed = sum(results)
    print(f"\n{passed}/{len(results)} regression checks pass")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
