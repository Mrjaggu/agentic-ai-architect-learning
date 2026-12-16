"""Teaching and independent practice for the system design case library."""
from pathlib import Path
from html import escape
import json
import design_views

ROOT = Path(__file__).parent


def rows(name, count):
    lines = (ROOT / f'design-{name}.txt').read_text().splitlines()
    if len(lines) != count:
        raise ValueError(f'Expected {count} entries in {name}')
    return [list(map(escape, line.split('|'))) for line in lines]


def foundations(topic, reveal):
    topics = []
    for i, (title, concept, prompt, answer) in enumerate(rows('foundations', 18), 1):
        body = f'<p>{concept}</p><h3>Try it on a live call</h3><p>{prompt}</p>'
        body += reveal('Check your reasoning', answer)
        if i == 18:
            body += '<p><a href="#system/5/learn">Work through the live voice assistant →</a></p>'
        topics.append(topic(f'step-{i}', title, body, 'Foundations'))
    return dict(id=0, module='Start here', title='From a business problem to a design', topics=topics)


def sizing(unit, demand, rate, voice):
    fields = [('Demand', demand), ('Capacity per worker', rate), ('Utilization %', 75),
              ('Spare workers', 1), ('Cost per worker-hour', 10), ('Hours provisioned', 24)]
    inputs = ''.join(f'<label>{label}<input type="number" value="{value}" min="{0 if i in (3,4) else 0.000001}" step="{"1" if i==3 else "any"}" {"max=100" if i==2 else ""} required></label>'
                     for i, (label, value) in enumerate(fields))
    note = ('One worker is one GPU. Compare 600 active streams with 1,500. At 75% utilization you need 11 versus 27 GPUs before spares. Silence must actually release compute for the first estimate to hold.'
            if voice else 'Treat a worker as one parallel processing unit. For a batch, use capacity within the same deadline. For storage, use records per shard. Benchmark the bottleneck before committing.')
    return f'''<p>{note}</p><strong>Demand and capacity in {unit}</strong>
<p>Illustrative inputs. Divide demand by usable capacity per worker, round up, then add spares. Pool cost covers the selected hours only, in your chosen currency.</p>
<div data-sizing><div class="calc-grid">{inputs}</div><output aria-live="polite"></output></div>
<p>Double demand. Can this work run in parallel? Check shared limits such as quotas, storage and hot keys before trusting the estimate. <a href="#calculators">More calculators</a></p>'''


def evolution(layers):
    nodes = ''.join(f'<span>{label}</span>' for label, _ in layers)

    return ('<div data-evolution><div class="actions">' +
            ''.join(f'<button class="btn-quiet" aria-pressed="{str(i==1).lower()}">V{i}</button>'
                    for i in range(1, 8)) + f'</div><div class="version-map" aria-label="Design responsibilities">{nodes}</div><ol aria-live="polite">' +
            ''.join(f'<li {"" if i==1 else "hidden"}><strong>{name}</strong><p>{why}</p></li>'
                    for i, (name, why) in enumerate(layers, 1)) + '</ol></div>')


def case(topic, reveal, data, n, start, line, stress):
    title, brief, questions, steps, architecture, math, shock, recovery, metrics, chapter = line.split('|')
    name, baseline, limit, deploy, unit, demand, rate = start
    if name != escape(title):
        raise ValueError(f'Wrong starting design for {title}')
    _, left, ld, right, rd, gate, test, yes, no, trace, trade, accept = map(escape, data[0][n-1])
    question, worked = stress.split('|')
    source, process, middle, evidence, end = steps.split(' > ')
    link = f'#system/{n}/'
    layers = [(source, baseline), (process, limit), (middle, f'Keep {ld} available for the decision.'),
              (evidence, f'Bring in {rd}. {test}?'), (gate, f'If yes, {yes}. Otherwise, {no}.'),
              ('Recovery', recovery), ('Production checks', f'{deploy} Track {metrics}.')]
    diagram, exercise = design_views.render(data,n,title,steps,shock,recovery).split('<h3>Implementation exercise</h3>')
    contract = dict(request_id='r17', operation_id='op4', inputs=[
        dict(source=left, ref='snapshot-12', required=ld),
        dict(source=right, ref='snapshot-47', required=rd)])
    payload = escape(json.dumps(contract, indent=2, ensure_ascii=False))
    sequence = f"""<h3>Trace a request in time order</h3>
    <ol><li><b>Caller → {gate}</b> · Submit operation op4 and the request scope.</li>
    <li><b>{gate} → {left}</b> · Resolve the first reference and capture its version.</li>
    <li><b>{gate} → {right}</b> · Resolve the second. Parallelize these reads only if neither depends on the other.</li>
    <li><b>{gate} → caller</b> · Return the outcome and versions. Recheck at the point of use if either can change.</li></ol>"""
    if n == 5:
        sequence += """<h3>Replay a late correction</h3><p>At 0 ms the customer finishes speaking. At 450 ms revision 2 omits the product. A second pass takes 500 ms. With 300 ms for lookup, 750 for generation and 150 for display, the result would arrive at 2,150 ms. Try an approved template instead. Removing generation brings this example down to 1,400 ms.</p><p>If the customer starts a new turn at 1,200 ms, even that faster suggestion may be stale. Check the active turn again at display time and suppress it.</p>"""
    stages = [
        ('Business context', f'<p>{brief}</p><p>Sketch what happens at <b>{end}</b>. Who acts on the result? What would a wrong result cost them?</p>'),
        ('Gather requirements', f'<p>{questions}</p><p>Write the expected behavior for both outcomes of “{test}?” Then choose a measurable constraint from this list and agree on a target with the owner.</p><p>{metrics}</p>'),
        ('Estimate the workload', f'<p>Convert the brief into {unit}. Name the multiplier that could change at peak and calculate before checking.</p>'+reveal('Worked estimate', math)),
        ('Draw the smallest useful design', f'<p>{baseline}</p><ol class="request-path" style="--count:3"><li>{source}</li><li>First prototype</li><li>{end}</li></ol><p>Use synthetic inputs. What can this prototype prove before adding more services?</p>'),
        ('Find the first limitation', f'<p>{limit}</p><p>Replay this case and mark the first point where your prototype lacks information.</p><p>{trace}</p>'),
        ('Evolve the architecture', '<p>Choose a version. Each step keeps the earlier decisions and highlights the next change. Predict what breaks if you remove it.</p>'+evolution(layers)),
        ('Inspect the components', f'<p>{architecture}</p>'+reveal(left, f'Read {ld}. Without this, {gate} lacks a verified input. Compare a fresh read with a versioned snapshot. Record missing reads and their latency.')+reveal(right, f'Check {rd}. A cached value can outlive its source. Compare versions before reuse and count stale results. When evidence is unavailable, record an unknown result and defer the dependent decision.')+reveal(gate, f'{test}? Implement this check outside free-form model output. Count each branch and sample outcomes. {trade}')),
        ('High-level design', '<p>Follow the request across the top, then trace both outcomes below. Which service owns the final decision?</p>'+diagram),
        ('Low-level design', f'<p>Inside {gate}, load both inputs for the same operation. Evaluate “{test}?” against the current versions. Record the decision and versions together.</p><ol><li>Missing required input → unknown. Defer and report the missing reference.</li><li>Check passes → {yes}.</li><li>Check fails on complete inputs → {no}.</li><li>On replay, check the stored outcome and revalidate freshness before acting again.</li></ol><p>{trace}</p>{sequence}'),
        ('API contract and data model', f'<p>Example internal POST /cases/{n}/evaluate. The server resolves authorized references and defines required fields. A request ID identifies one attempt. The operation ID survives retries.</p><pre><code>{payload}</code></pre><p>Return the operation ID, evidence versions, decision and reason. Return <b>yes</b> ({yes}), <b>no</b> ({no}) or <b>unknown</b> (required evidence missing). A decision response alone cannot establish whether an external action succeeded. Verify the downstream record separately.</p>'),
        ('Deploy the system', f'<p>{deploy}</p><p>Roll out on a small traffic slice after replaying recorded examples offline. Compare with the current path. Route new traffic back if the acceptance test fails and reconcile work already in flight.</p>'),
        ('Size capacity and cost', f'<p>{math}</p>'+sizing(unit,demand,rate,n==5)+reveal(question,worked)),
        ('Recover from failure', f'<p>{shock}</p><p>Which work stops immediately, which can wait and how will you verify recovery?</p>'+reveal('Compare recovery plans', recovery)),
        ('Secure the decision', f'<p>Draw the trust boundary around {left} and {right}. Derive scope from authenticated identity and check both references before reading. Keep permission to evaluate separate from permission to perform “{yes}”.</p><p>Test with an out-of-scope reference. Expect denial before data reaches the model. Audit the operation ID, policy version and outcome without copying raw payloads.</p>'),
        ('Evaluate before release', f'<p>{metrics}</p><p>Replay the same inputs against baseline and candidate. Count failures over all eligible attempts, including timeouts. Slice by input type and compare the worst group with the overall result.</p><p><b>Acceptance test</b> · {accept}</p>'),
        ('Implement one decision', exercise+f'<p>Replace synthetic inputs one adapter at a time. Trace each result back to {left} and {right}. <a href="#ch{int(chapter):02}">Review chapter {chapter}</a></p>'),
        ('Defend your architecture', f'<p>Explain in 90 seconds why the first design failed, what you added and when you would simplify it. Then answer this follow-up.</p><p>{question}</p>'+reveal('Compare the reasoning',f'{trade} {worked}')+f'<p><a href="{link}practice">Try without the walkthrough →</a></p>')]
    body = '<div data-guide><strong aria-live="polite"></strong>'
    for i, (label, content) in enumerate(stages, 1):
        body += f'<details class="recap"><summary>{i:02} · {label}</summary>{content}<label><input type="checkbox" data-stage="{i}"> Mark step {i} complete</label></details>'
    practice = f'''<p>{brief}</p><p>Draw the path from input to outcome. Estimate load, identify the decision owner and include a failure branch. Write down one alternative you rejected.</p>
<label>Your design · saved in this browser<textarea data-draft rows="9"></textarea></label>
{reveal('Hint 1 · Clarify scope',questions)}
{reveal('Hint 2 · Test the simplest design',limit)}
{reveal('Hint 3 · Identify the decision',f'Combine {left} and {right}. Ask “{test}?”')}
<h3>Change one assumption</h3><p>{question}</p><p>Revise your estimate. Explain which component changes first and how you would test it.</p>
<a href="{link}solution">Compare with the reference</a> · <a href="{link}brief">Take the timed interview</a>'''
    return [topic('learn',title+' · guided design',body+'</div>','Learn design'),
            topic('practice',title+' · independent practice',practice,'Practice design')]
