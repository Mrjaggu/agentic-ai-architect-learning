"""Build accessible architecture maps and examples without a diagram CDN."""
from html import escape
from pathlib import Path
import re

ROOT=Path(__file__).parent

def load():
    rows=[line.split('|') for line in (ROOT/'design-decisions.txt').read_text().splitlines()]
    source=(ROOT.parent/'labs/design-examples.py').read_text()
    parts=re.split(r'^# Case (\d+)\n',source,flags=re.M)
    examples={int(i):code.strip() for i,code in zip(parts[1::2],parts[2::2])}
    if len(rows)!=30 or set(examples)!=set(range(1,31)):
        raise ValueError('Each design needs a decision and an independent Python example')
    return rows,examples

def render(data,n,title,steps,shock,recovery):
    rows,examples=data
    name,left,ld,right,rd,gate,test,yes,no,trace,trade,accept=map(escape,rows[n-1])
    if name!=title:
        raise ValueError(f'Case order mismatch: {title}')
    stages=steps.split(' > ')
    path=''.join(f'<li>{escape(step)}</li>' for step in stages)
    return f"""
<figure class="decision-map">
<figcaption><strong>{name}</strong><span>Component map · {n:02}</span></figcaption>
<div class="map-label">Request path</div>
<ol class="request-path" style="--count:{len(stages)}">{path}</ol>
<div class="map-label">Decision inputs</div>
<div class="decision-pair"><div><strong>{left}</strong><span>{ld}</span></div><div><strong>{right}</strong><span>{rd}</span></div></div>
<div class="map-join" aria-hidden="true"></div>
<div class="decision-gate"><strong>{gate}</strong><span>{test}?</span></div>
<div class="map-join split" aria-hidden="true"></div>
<div class="decision-pair outcomes"><div><b>Yes</b><strong>{yes}</strong></div><div><b>No</b><strong>{no}</strong></div></div>
<div class="trace-tabs" role="group" aria-label="Trace scenario"><button type="button" aria-pressed="true">Worked example</button><button type="button" aria-pressed="false">Inject failure</button></div>
<div class="trace-readout" aria-live="polite"><div>{trace}</div><div hidden><strong>{escape(shock)}</strong> {escape(recovery)}</div></div>
</figure>
<h3>Trade-off to defend</h3><p>{trade}</p>
<h3>Implementation exercise</h3>
<p>Predict the output, then run this isolated Python 3.10+ example with synthetic inputs. Change one input to trigger the other branch. The example tests one decision in the architecture.</p>
<pre><code class="language-python">{escape(examples[n])}</code></pre>
<p><strong>Acceptance test</strong> · {accept}</p>"""
