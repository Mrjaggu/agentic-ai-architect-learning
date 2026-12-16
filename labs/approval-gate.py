"""Offline teaching simulation. All data and ledger effects are synthetic."""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Terms:
    customer: str
    transaction: str
    amount_paise: int
    months: int
    quote: str

# The test harness supplies trusted state. A real service must independently
# authenticate approvals, check expiry and persist state across workers.
class Gate:
    def __init__(self):
        self.actions = {}
        self.ledger = {}
        self.events = []

    def request(self, terms, approval, *, dispute, scopes, eligible=True, stopped=False, timeout=False):
        key = (terms.customer, terms.transaction)
        def finish(reason):
            self.events.append((key, reason))
            return reason
        if stopped or 'lookup' not in scopes:
            return finish('blocked')
        self.events.append((key, 'lookup'))
        if key in self.actions:
            if self.actions[key] != terms:
                return finish('conflicting request')
            return finish('posted' if key in self.ledger else 'reconcile')
        if dispute != 'clear' or not eligible:
            return finish('hold')
        if 'convert' not in scopes or approval != terms:
            return finish('authorization required')
        self.actions[key] = terms
        self.ledger[key] = terms
        return finish('unknown' if timeout else 'posted')

if __name__ == '__main__':
    gate = Gate()
    terms = Terms('synthetic-A','charge-7',120000,6,'offer-v1')
    allowed = {'lookup','convert'}
    def attempt(**kwargs):
        return gate.request(terms, kwargs.pop('approval', terms),
                            dispute=kwargs.pop('dispute','clear'),
                            scopes=kwargs.pop('scopes',allowed), **kwargs)
    assert attempt(dispute='open') == 'hold'
    assert attempt(dispute='unavailable') == 'hold'
    assert attempt(eligible=False) == 'hold'
    assert attempt(approval=None) == 'authorization required'
    assert attempt(approval=replace(terms, months=9)) == 'authorization required'
    assert attempt(scopes={'lookup'}) == 'authorization required'
    assert attempt(stopped=True) == 'blocked'
    assert not gate.ledger
    assert attempt(timeout=True) == 'unknown'
    assert attempt() == 'posted'
    assert len(gate.ledger) == 1
    assert gate.request(replace(terms,quote='v2'),terms,dispute='clear',scopes=allowed)=='conflicting request'
    print(gate.events)
    print('PASS: one simulated posting after approval and reconciliation')
