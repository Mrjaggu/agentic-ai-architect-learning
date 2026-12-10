"""Memory that knows what it is not (Ch 9 §8b).

Memory may hold preferences and context across sessions. It is never the source of truth for
mutable state that gates an action. The authority map says, per field, which system answers.
"""
from datetime import datetime, timezone

AUTHORITY = {
    "contact_channel": "memory",      # the customer told us; memory is the right home
    "language": "memory",
    "account_status": "core_banking", # memory may cache it for conversation, never for an action
    "emi_due": "loans",
    "charge_amount": "card_system",
    "charge_state": "card_system",
}


class Memory:
    def __init__(self, db):
        self.db = db

    def remember(self, customer_id, key, value, source):
        self.db.execute("INSERT OR REPLACE INTO memory VALUES (?,?,?,?,?)",
                        (customer_id, key, value, source, datetime.now(timezone.utc).isoformat(timespec="seconds")))

    def recall(self, customer_id, key):
        row = self.db.execute("SELECT * FROM memory WHERE customer_id=? AND key=?", (customer_id, key)).fetchone()
        return dict(row) if row else None

    def for_action(self, customer_id, key):
        """Return a value usable for a consequential action — or refuse, naming the authority."""
        authority = AUTHORITY.get(key, "unknown")
        if authority != "memory":
            raise LookupError(f"{key} must be read from {authority} before an action, not from memory")
        return self.recall(customer_id, key)

    def all(self, customer_id):
        return [dict(r) for r in self.db.execute("SELECT * FROM memory WHERE customer_id=?", (customer_id,))]
