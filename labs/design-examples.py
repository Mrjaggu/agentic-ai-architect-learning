"""Independent synthetic interview examples. Run all with python3 labs/design-examples.py."""
# Case 1
def convert(dispute, consent, quote):
    return 'submit' if dispute == 'clear' and consent == quote and quote else 'hold'

approved = ('charge7', 120000, 6, 'v1')
assert convert('open', approved, approved) == 'hold'
assert convert('clear', approved, ('charge7', 120000, 9, 'v2')) == 'hold'
print(convert('clear', approved, approved))

# Case 2
def packet(income, debts, source_version):
    return source_version, income, debts, round(debts / income, 3)

before = packet(80000, 24000, 'slip-1')
after = packet(68000, 24000, 'slip-2')
assert before != after
print(before[-1], after[-1], 'review again')

# Case 3
neighbors = {'kiosk': set(range(900)), 'device7': {8, 17}}
def expand(device, budget=20):
    users = neighbors[device]
    return sorted(users) if len(users) <= budget else 'shared hub review'

assert expand('kiosk') == 'shared hub review'
print(expand('device7'))

# Case 4
events = [('tx7', 2, 700), ('tx7', 1, 900), ('tx7', 2, 700)]
latest = {}
for key, version, amount in events:
    if key not in latest or version > latest[key][0]:
        latest[key] = version, amount
total = sum(amount for _, amount in latest.values())
assert total == 700
print(total)

# Case 5
latest = {}
def suggest(turn, revision, stable, elapsed_ms, evidence):
    if revision <= latest.get(turn, -1):
        return 'ignore stale revision'
    latest[turn] = revision
    if not stable or elapsed_ms > 2000 or not evidence:
        return 'suppress or withdraw'
    return 'display ' + evidence

turn = ('call7', 'customer', 3)
assert suggest(turn, 2, True, 1650, 'housing loan').startswith('display')
assert suggest(turn, 1, True, 800, 'card').startswith('ignore')
print(suggest(turn, 3, True, 2150, 'housing loan'))

# Case 6
# Simulate an external posting whose reply was lost.
receipts = {'reversal-77': 'posted'}
def reconcile(key):
    return receipts.get(key, 'pending review')

assert reconcile('reversal-77') == 'posted'
assert len(receipts) == 1
print(reconcile('reversal-78'))

# Case 7
from datetime import date
def check_dates(issue, expiry):
    try:
        return 'valid order' if date.fromisoformat(issue) < date.fromisoformat(expiry) else 'review'
    except ValueError:
        return 'review'

assert check_dates('2030-01-01', '2025-01-01') == 'review'
print(check_dates('2025-01-01', '2030-01-01'))

# Case 8
# Each tuple is effective day, first known day, revision, amount.
rules = [(1, 1, 1, 250), (1, 15, 2, 200)]
def fee(event, known):
    valid = [r for r in rules if r[0] <= event and r[1] <= known]
    return max(valid, key=lambda r: r[2])[3] if valid else None

assert fee(10, 10) == 250
print(fee(10, 20))

# Case 9
def checkout(accepted, live, stock):
    if accepted != live or stock < 1:
        return 'refresh'
    return 'request conditional reservation'

assert checkout(('v1',900), ('v2',950), 2) == 'refresh'
print(checkout(('v2',950), ('v2',950), 2))

# Case 10
def normalize(unit, districts):
    options = set(districts)
    return (unit, next(iter(options)) if len(options) == 1 else 'ask district')

result = normalize('12B', ['north', 'south'])
assert result == ('12B', 'ask district')
print(result)

# Case 11
import sqlite3
db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE orders(id PRIMARY KEY, stage, rev)')
db.execute("INSERT INTO orders VALUES(42,'picked up',8)")
changed = db.execute("UPDATE orders SET stage='cancelled', rev=rev+1 "
                     "WHERE id=? AND rev=? AND stage='preparing'", (42,7))
assert changed.rowcount == 0
print('refresh order')
db.close()

# Case 12
def itinerary(statuses):
    if 'unknown' in statuses:
        return 'reconcile'
    return 'issue' if statuses == ('confirmed','confirmed') else 'review'

assert itinerary(('confirmed','unknown')) == 'reconcile'
print(itinerary(('confirmed','confirmed')))

# Case 13
ranked = ['X100 Pro','X100','X100']
def pin(query, candidates):
    unique = dict.fromkeys(candidates)
    return sorted(unique, key=lambda sku: sku.casefold() != query.casefold())

assert pin('x100', ranked) == ['X100','X100 Pro']
print(pin('explore', ranked))

# Case 14
def pick(consent, history, ranked):
    if not consent:
        return 'contextual feed'
    return next((x for x in ranked if history[-10:].count(x) < 4), 'explore')

assert pick(False, [], ['cricket']) == 'contextual feed'
print(pick(True, ['cricket'] * 4, ['cricket','travel']))

# Case 15
def can_reuse(sources, permitted):
    return bool(sources) and sources <= permitted

lineage = {'handbook','annex'}
assert not can_reuse(lineage, {'handbook'})
print(can_reuse(lineage, {'handbook','annex'}))

# Case 16
orders = {1: 500, 2: 500}
item_orders = [1,1,1,2]
naive = sum(orders[i] for i in item_orders)
correct = sum(orders[i] for i in set(item_orders))
assert (naive, correct) == (2000, 1000)
print(naive, correct)

# Case 17
def review(base, head, tests):
    return 'review' if base == head and tests and all(tests) else 'hold'

assert review('abc','def',[True]) == 'hold'
print(review('def','def',[True,True]))

# Case 18
from datetime import date, timedelta
days = [date(2026,6,29) + timedelta(days=i) for i in range(5)]
versions = ['A' if d < date(2026,7,1) else 'B' for d in days]
assert versions == ['A','A','B','B','B']
print(versions)

# Case 19
def rollout(required, fresh_results):
    return bool(required) and all(fresh_results.get(r) is True for r in required)

assert not rollout(['A','B'], {'A':True})
print(rollout(['A','B'], {'A':True,'B':True}))

# Case 20
depends = {'calendar':['delivery','notice'], 'notice':['payment']}
pending, seen = ['calendar'], set()
while pending:
    node = pending.pop()
    if node not in seen:
        seen.add(node)
        pending.extend(depends.get(node, []))
assert len(seen) == 4
print(sorted(seen))

# Case 21
def eligible(patient, encounter, rows):
    return [ref for p,e,ref in rows if (p,e) == (patient,encounter)]

refs = eligible('A',7,[('A',6,'old'),('A',7,'current'),('B',7,'other')])
assert refs == ['current']
print(refs)

# Case 22
def related(claim, fingerprint, archive):
    return sorted(archive.get(fingerprint,set()) - {claim})

index = {'hashA':{7,9}}
assert related(7,'hashA',index) == [9]
print(related(7,'hashA',index))

# Case 23
manuals = [('edition1',2,4),('edition2',5,7)]
def compatible(version):
    return [doc for doc,lo,hi in manuals if lo <= version <= hi]

assert compatible(4) == ['edition1']
print(compatible(8) or 'request manual')

# Case 24
import sqlite3
db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE stock(id PRIMARY KEY, qty)')
db.execute('INSERT INTO stock VALUES(1,10)')
def reserve(n):
    assert n > 0
    return db.execute('UPDATE stock SET qty=qty-? WHERE id=1 AND qty>=?', (n,n)).rowcount

assert reserve(6) == 1
assert reserve(6) == 0
print(db.execute('SELECT qty FROM stock').fetchone()[0])
db.close()

# Case 25
def correlate(age_minutes, upstream_a, upstream_b):
    return 'group' if 0 <= age_minutes <= 5 and upstream_a and upstream_a == upstream_b else 'separate'

assert correlate(1440,'P','P') == 'separate'
print(correlate(1,'P','P'))

# Case 26
# Single-process illustration, after reserving 4,000 from 10,000.
available, pending = 6000, {'req7':4000}
for request, used in [('req7',2600), ('req7',2600)]:
    if request in pending:
        available += pending.pop(request) - used
assert available == 7400
print(available)

# Case 27
from math import ceil
def admit(tokens, free_blocks, reserve):
    return ceil(tokens / 16) <= free_blocks - reserve

assert not admit(64000,4100,200)
print(admit(64000,4200,200))

# Case 28
def release(success, baseline, critical):
    return success >= baseline and critical == 0

assert not release(97,95,1)
print(release(97,95,0))

# Case 29
approved = ('refund','v1','INR',250)
def verify(command):
    return 'allow' if command == approved else 'reapprove'

assert verify(('refund','v2','paise',250)) == 'reapprove'
print(verify(approved))

# Case 30
delta = {'en':.02, 'ta':-.12, 'hi':-.04}
routes = {lang:'previous' if change < -.02 else 'candidate'
          for lang,change in delta.items()}
assert routes['ta'] == routes['hi'] == 'previous'
print(routes)
