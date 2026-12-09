"""
Diagram specs for the course visuals — rendered by reader/diagrams.py.

Each entry: name -> {title, desc, w, h, heading?, nodes[], edges[], groups[],
notes[], legend[]}. Coordinates are in SVG units (width usually 760).
Node: {id, x, y, w, h, label, sub, kind, dashed?}. Kinds: neutral, accent,
teal, green, amber, red, sky, purple. Edge: {from, to, label?, sides?,
via?, elbow?, dashed?, kind?}.
"""

SPECS = {}


def spec(name, **kw):
    kw.setdefault("desc", kw["title"])
    kw.setdefault("groups", [])
    kw.setdefault("edges", [])
    kw.setdefault("notes", [])
    kw.setdefault("legend", [])
    SPECS[name] = kw


def row(ids, y, h, x0=15, w=160, gap=30, kinds=None, labels=None, subs=None):
    out = []
    for k, i in enumerate(ids):
        out.append({"id": i, "x": x0 + k * (w + gap), "y": y, "w": w, "h": h,
                    "label": labels[k] if labels else i,
                    "sub": subs[k] if subs else "",
                    "kind": kinds[k] if kinds else "neutral"})
    return out


def chain(ids, **kw):
    return [{"from": a, "to": b, **kw} for a, b in zip(ids, ids[1:])]


# ---------------------------------------------------------------- ch16
spec("ch16-three-questions",
     title="Monitoring vs observability vs traceability",
     w=760, h=250,
     nodes=row(["mon", "obs", "tra"], 50, 120, x0=20, w=210, gap=45,
               kinds=["neutral", "accent", "teal"],
               labels=["Monitoring", "Observability", "Traceability"],
               subs=["Is it healthy right now?\nuptime · latency · errors",
                     "What did the agent do?\ntraces · spans · trajectory",
                     "Why does this output exist,\nand who is accountable?\nchange ledger · decision records"]),
     edges=chain(["mon", "obs", "tra"]),
     notes=[{"x": 125, "y": 200, "text": "Like a cockpit dashboard"},
            {"x": 380, "y": 200, "text": "Like a flight recorder"},
            {"x": 635, "y": 200, "text": "Like a maintenance logbook"},
            {"x": 380, "y": 232, "text": "An agent can be healthy on the left and still wrong on the right."}])

_bars = [
    ("invoke_agent  dispute_investigator", [(170, 730)], "accent"),
    ("chat  model call #1", [(175, 258)], "sky"),
    ("execute_tool  get_transactions", [(262, 330)], "teal"),
    ("retrieval  policy_index", [(334, 372)], "purple"),
    ("chat  model call #2", [(376, 440)], "sky"),
    ("invoke_agent  exposure_analysis", [(444, 640)], "accent"),
    ("    chat  (sub-agent)", [(448, 520)], "sky"),
    ("    execute_tool  get_exposure", [(524, 556), (560, 590), (594, 624)], "red"),
    ("chat  final synthesis", [(644, 726)], "sky"),
]
_nodes, _notes = [], []
for r, (name, spans, kind) in enumerate(_bars):
    y = 48 + r * 30
    _notes.append({"x": 14, "y": y + 9, "text": name, "anchor": "start"})
    for k, (a, b) in enumerate(spans):
        a, b = 245 + (a - 170) * 495 / 560, 245 + (b - 170) * 495 / 560
        _nodes.append({"id": f"b{r}_{k}", "x": round(a, 1), "y": y, "w": round(b - a, 1), "h": 18,
                       "kind": kind, "rx": 4, "dashed": r == 5})
_notes += [{"x": 600, "y": 320, "text": "red: same tool ×3 — retry or loop?", "anchor": "middle"},
           {"x": 245, "y": 340, "text": "0 s", "anchor": "middle"},
           {"x": 490, "y": 340, "text": "time →", "anchor": "middle"},
           {"x": 740, "y": 340, "text": "38 s", "anchor": "middle"}]
spec("ch16-trace-waterfall",
     title="Trace waterfall of one agent run",
     desc="The root invoke_agent span spans the run; model calls, a tool call, a retrieval and a sub-agent nest beneath it. Three repeated get_exposure calls stand out as a possible retry loop.",
     w=760, h=380, nodes=_nodes, notes=_notes,
     legend=[{"x": 245, "y": 356, "kind": "accent", "text": "agent"},
             {"x": 320, "y": 356, "kind": "sky", "text": "model call"},
             {"x": 425, "y": 356, "kind": "teal", "text": "tool"},
             {"x": 490, "y": 356, "kind": "purple", "text": "retrieval"},
             {"x": 585, "y": 356, "kind": "red", "text": "repeated call"}])

spec("ch16-traceability-chain",
     title="The traceability chain",
     w=760, h=330,
     nodes=row(["out", "dec", "ctx", "src"], 50, 66, kinds=["accent"] * 4,
               labels=["Output", "Decision", "Context seen", "Sources & tools"],
               subs=["fee waiver ₹750", "approve + evidence", "sections, budgets", "policy v7 · call #41"])
     + [{"id": "cfg", "x": 585, "y": 190, "w": 160, "h": 66, "label": "Config version", "sub": "fp:9c1e", "kind": "teal"},
        {"id": "chg", "x": 395, "y": 190, "w": 160, "h": 66, "label": "Change", "sub": "CHG-2291 in ledger", "kind": "teal"},
        {"id": "apr", "x": 205, "y": 190, "w": 160, "h": 66, "label": "Approver", "sub": "model-risk reviewer", "kind": "green"}],
     edges=chain(["out", "dec", "ctx", "src"]) + [{"from": "src", "to": "cfg", "sides": ("b", "t")}]
     + chain(["cfg", "chg", "apr"]),
     notes=[{"x": 100, "y": 223, "text": "accountable\nhuman", "anchor": "middle"},
            {"x": 380, "y": 292, "text": "Read backwards to explain one output.  Read forwards to find every run a change touched."}])

spec("ch16-pipeline",
     title="One telemetry pipeline, many audiences",
     w=760, h=330,
     nodes=[
         {"id": "s1", "x": 15, "y": 50, "w": 175, "h": 66, "label": "Bank's own agents", "sub": "OTel SDK spans", "kind": "accent"},
         {"id": "s2", "x": 15, "y": 140, "w": 175, "h": 66, "label": "Coding & vendor agents", "sub": "native OTel export", "kind": "accent"},
         {"id": "s3", "x": 15, "y": 230, "w": 175, "h": 66, "label": "Model gateway", "sub": "every model call", "kind": "accent"},
         {"id": "col", "x": 225, "y": 50, "w": 160, "h": 246, "label": "OTel Collector",
          "sub": "redact PII\ntail-sample\nadd team / cost centre\nmap names → gen_ai.*", "kind": "amber"},
         {"id": "t1", "x": 420, "y": 50, "w": 165, "h": 66, "label": "LLM trace store", "sub": "self-hosted", "kind": "teal"},
         {"id": "t2", "x": 420, "y": 140, "w": 165, "h": 66, "label": "APM & metrics", "sub": "health, alarms", "kind": "teal"},
         {"id": "t3", "x": 420, "y": 230, "w": 165, "h": 66, "label": "Audit store", "sub": "append-only", "kind": "teal"},
         {"id": "a1", "x": 615, "y": 50, "w": 135, "h": 66, "label": "Engineers", "sub": "debug, evals", "kind": "neutral"},
         {"id": "a2", "x": 615, "y": 140, "w": 135, "h": 66, "label": "SRE & FinOps", "sub": "SLOs, spend", "kind": "neutral"},
         {"id": "a3", "x": 615, "y": 230, "w": 135, "h": 66, "label": "Risk & audit", "sub": "decisions, policy", "kind": "neutral"},
     ],
     edges=[{"from": "s1", "to": "col"}, {"from": "s2", "to": "col"}, {"from": "s3", "to": "col"},
            {"from": "col", "to": "t1", "sides": ("r", "l"), "via": [(402, 83)]},
            {"from": "col", "to": "t2"},
            {"from": "col", "to": "t3", "sides": ("r", "l"), "via": [(402, 263)]},
            {"from": "t1", "to": "a1"}, {"from": "t2", "to": "a2"}, {"from": "t3", "to": "a3"}],
     notes=[{"x": 380, "y": 318, "text": "Redact at the collector, never at the dashboard. One pipeline, so debug and audit never disagree."}])

# ---------------------------------------------------------------- ch29
spec("ch29-recovery-loop",
     title="The recovery loop for a broken agentic system",
     desc="Detect, contain, preserve evidence, diagnose, remediate, verify, learn — then back to detection with a harder system.",
     w=760, h=330,
     nodes=row(["det", "con", "pre", "dia"], 50, 66,
               kinds=["neutral", "red", "red", "accent"],
               labels=["1 · Detect", "2 · Contain", "3 · Preserve", "4 · Diagnose"],
               subs=["signals fire", "lower autonomy", "freeze evidence", "bisect changes"])
     + [{"id": "rem", "x": 585, "y": 180, "w": 160, "h": 66, "label": "5 · Remediate", "sub": "roll back, repair", "kind": "accent"},
        {"id": "ver", "x": 395, "y": 180, "w": 160, "h": 66, "label": "6 · Verify", "sub": "replay + evals", "kind": "teal"},
        {"id": "lrn", "x": 205, "y": 180, "w": 160, "h": 66, "label": "7 · Learn", "sub": "new eval + guardrail", "kind": "green"}],
     edges=chain(["det", "con", "pre", "dia"]) + [{"from": "dia", "to": "rem", "sides": ("b", "t")}]
     + chain(["rem", "ver", "lrn"]) + [{"from": "lrn", "to": "det", "sides": ("l", "b"), "via": [(95, 213)], "dashed": True}],
     notes=[{"x": 60, "y": 160, "text": "harder\nsystem", "anchor": "middle"}],
     legend=[{"x": 120, "y": 290, "kind": "red", "text": "Stabilize first — never let the agent fix itself"},
             {"x": 470, "y": 290, "kind": "teal", "text": "Then repair, prove, harden"}])


# ---------------------------------------------------------------- ch17
spec("ch17-anatomy",
     title="Anatomy of an agent eval",
     w=760, h=270,
     nodes=[
         {"id": "task", "x": 10, "y": 100, "w": 120, "h": 70, "label": "Task", "sub": "input + success\ncriteria", "kind": "neutral"},
         {"id": "tr3", "x": 168, "y": 88, "w": 120, "h": 70, "kind": "accent", "dashed": True},
         {"id": "tr2", "x": 162, "y": 94, "w": 120, "h": 70, "kind": "accent", "dashed": True, "solid": True},
         {"id": "tr", "x": 156, "y": 100, "w": 120, "h": 70, "label": "Trials × k", "sub": "clean env each", "kind": "accent", "solid": True},
         {"id": "txt", "x": 318, "y": 55, "w": 125, "h": 62, "label": "Transcript", "sub": "what it said & did", "kind": "sky"},
         {"id": "oc", "x": 318, "y": 155, "w": 125, "h": 62, "label": "Outcome", "sub": "final world state", "kind": "teal"},
         {"id": "gm", "x": 478, "y": 40, "w": 115, "h": 50, "label": "Model judge", "kind": "purple"},
         {"id": "gc", "x": 478, "y": 110, "w": 115, "h": 50, "label": "Code checks", "kind": "purple"},
         {"id": "gh", "x": 478, "y": 180, "w": 115, "h": 50, "label": "Human review", "kind": "purple"},
         {"id": "su", "x": 625, "y": 55, "w": 125, "h": 62, "label": "Suite score", "sub": "pass@1 · pass^k", "kind": "amber"},
         {"id": "ga", "x": 625, "y": 155, "w": 125, "h": 62, "label": "Gate", "sub": "vs baseline", "kind": "green"},
     ],
     edges=[{"from": "task", "to": "tr"},
            {"from": "tr", "to": "txt", "sides": ("r", "l")}, {"from": "tr", "to": "oc", "sides": ("r", "l")},
            {"from": "txt", "to": "gm", "sides": ("r", "l")}, {"from": "oc", "to": "gc", "sides": ("r", "l")},
            {"from": "txt", "to": "gh", "sides": ("r", "l"), "dashed": True},
            {"from": "gm", "to": "su", "sides": ("r", "l")}, {"from": "gc", "to": "su", "sides": ("r", "l")},
            {"from": "su", "to": "ga", "sides": ("b", "t")}],
     notes=[{"x": 380, "y": 252, "text": "Grade the outcome wherever one exists — the database is the truth, not the transcript."}])

# pass@k vs pass^k chart, p = 0.75, k = 1..10
_X0, _X1, _Y0, _Y1 = 90, 700, 245, 55
def _px(k): return _X0 + (k - 1) * (_X1 - _X0) / 9
def _py(v): return _Y0 - v * (_Y0 - _Y1)
_at = [(_px(k), _py(1 - 0.25 ** k)) for k in range(1, 11)]
_hat = [(_px(k), _py(0.75 ** k)) for k in range(1, 11)]
def _poly(pts, color, dash=""):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polyline points="{d}" fill="none" style="stroke:{color}" stroke-width="2.5"{dash}/>'
_raw = [f'<line x1="{_X0}" y1="{_Y0}" x2="{_X1}" y2="{_Y0}" class="dg-e"/>',
        f'<line x1="{_X0}" y1="{_Y0}" x2="{_X0}" y2="{_Y1}" class="dg-e"/>']
for v in (0, 0.5, 1.0):
    y = _py(v)
    _raw.append(f'<line x1="{_X0}" y1="{y:.1f}" x2="{_X1}" y2="{y:.1f}" class="dg-e" stroke-dasharray="2 5" opacity="0.5"/>')
    _raw.append(f'<text class="dg-s" x="{_X0 - 10}" y="{y:.1f}" text-anchor="end" dominant-baseline="central">{int(v * 100)}%</text>')
for k in range(1, 11):
    _raw.append(f'<text class="dg-s" x="{_px(k):.1f}" y="{_Y0 + 18}" text-anchor="middle">{k}</text>')
_raw += [_poly(_at, "#6366f1"), _poly(_hat, "#ef4444")]
for x, y in (_at[2], _hat[2]):
    _raw.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" style="fill:var(--card-bg,#fff);stroke:#64748b" stroke-width="1.5"/>')
spec("ch17-pass-k",
     title="pass@k vs pass^k at 75% per-trial success",
     desc="As the number of trials k grows from 1 to 10, pass@k rises toward 100% while pass^k falls toward 6%. At k=3, pass@3 is about 98% and pass^3 about 42%.",
     w=760, h=300, raw=_raw,
     notes=[{"x": _at[2][0] + 8, "y": _at[2][1] + 18, "text": "pass@3 ≈ 98%", "anchor": "start"},
            {"x": _hat[2][0] - 12, "y": _hat[2][1] + 20, "text": "pass^3 ≈ 42%", "anchor": "end"},
            {"x": 640, "y": _py(1 - 0.25 ** 10) - 16, "text": "pass@k — can it?", "anchor": "middle", "cls": "dg-t"},
            {"x": 640, "y": _py(0.75 ** 10) - 18, "text": "pass^k — will it, every time?", "anchor": "middle", "cls": "dg-t"},
            {"x": 395, "y": 285, "text": "trials (k)"}])

spec("ch17-flywheel",
     title="The eval flywheel",
     w=760, h=290,
     nodes=[
         {"id": "tr", "x": 15, "y": 50, "w": 210, "h": 66, "label": "Production traces", "sub": "failures, complaints, HITL fixes", "kind": "sky"},
         {"id": "ea", "x": 275, "y": 50, "w": 210, "h": 66, "label": "Error analysis", "sub": "read, label, cluster", "kind": "amber"},
         {"id": "ec", "x": 535, "y": 50, "w": 210, "h": 66, "label": "Eval cases", "sub": "golden · hard · red-team", "kind": "purple"},
         {"id": "ci", "x": 535, "y": 180, "w": 210, "h": 66, "label": "CI gate", "sub": "pass^k vs baseline", "kind": "green"},
         {"id": "ca", "x": 275, "y": 180, "w": 210, "h": 66, "label": "Canary release", "sub": "online evals on a slice", "kind": "teal"},
     ],
     edges=chain(["tr", "ea", "ec"]) + [{"from": "ec", "to": "ci", "sides": ("b", "t")}, {"from": "ci", "to": "ca"},
            {"from": "ca", "to": "tr", "sides": ("l", "b"), "via": [(120, 213)], "dashed": True}],
     notes=[{"x": 80, "y": 150, "text": "new traffic,\nnew traces", "anchor": "middle"}])

_slices = ["Automated\nevals", "Production\nmonitoring", "A/B\ntests", "User\nfeedback", "Transcript\nreview", "Human\nstudies"]
_gaps = [(118, 146), (112, 140), (60, 86), (150, 178), (90, 116), (170, 196)]
_sn, _snotes = [], []
for k, (name, (g0, g1)) in enumerate(zip(_slices, _gaps)):
    x = 130 + k * 100
    _sn.append({"id": f"s{k}a", "x": x, "y": 50, "w": 34, "h": g0 - 50, "kind": "amber", "rx": 4})
    _sn.append({"id": f"s{k}b", "x": x, "y": g1, "w": 34, "h": 220 - g1, "kind": "amber", "rx": 4})
    _snotes.append({"x": x + 17, "y": 246, "text": name, "anchor": "middle", "lh": 15})
spec("ch17-swiss-cheese",
     title="Swiss-cheese defense for agent quality",
     desc="Six layers each have holes in different places; a failure passing through the holes in automated evals and production monitoring is stopped by A/B tests.",
     w=760, h=280, nodes=_sn,
     raw=['<path d="M 30 130 L 326 130" style="stroke:#ef4444" stroke-width="2.2" fill="none" marker-end="url(#ah-c)"/>'],
     notes=_snotes + [{"x": 60, "y": 112, "text": "a failure", "anchor": "middle"},
                      {"x": 410, "y": 30, "text": "No layer catches everything — each covers holes in the others."}])

# ---------------------------------------------------------------- primer
_mods = [("A", "Foundations", "Ch 1–3"), ("B", "Orchestration & harness", "Ch 4–9"),
         ("C", "Knowledge", "Ch 10–12"), ("D", "Tools, MCP, multi-agent", "Ch 13–15"),
         ("E", "Production AI", "Ch 16–18"), ("F", "Governance & platform", "Ch 19–23"),
         ("G", "Architect's toolkit", "Ch 24–28"), ("H", "Operate & recover", "Ch 29–31 · new")]
_mn = [{"id": "start", "x": 255, "y": 45, "w": 250, "h": 56, "label": "Start here",
        "sub": "Overview · What's new · Ch 0", "kind": "green"}]
for k, (m, name, chs) in enumerate(_mods):
    r, c = divmod(k, 4)
    _mn.append({"id": m, "x": 15 + c * 187, "y": 135 + r * 100, "w": 170, "h": 60,
                "label": f"{m} · {name}" if len(name) <= 16 else f"{m} · " + {"B": "Orchestration", "D": "Tools & MCP", "F": "Governance", "G": "Toolkit"}.get(m, name),
                "sub": chs, "kind": "amber" if m == "H" else ("teal" if r else "accent")})
spec("primer-course-map",
     title="Course map",
     w=760, h=332, nodes=_mn,
     edges=[{"from": "start", "to": "A", "sides": ("b", "t"), "via": [(380, 118), (100, 118)]}]
     + chain(["A", "B", "C", "D"])
     + [{"from": "D", "to": "E", "sides": ("b", "t"), "via": [(661, 215), (100, 215)]}]
     + chain(["E", "F", "G", "H"]),
     notes=[{"x": 380, "y": 318, "text": "Every module adds a layer to one running design: an enterprise agentic AI platform for a bank."}])

spec("primer-agent-loop",
     title="The agent loop",
     w=760, h=300,
     groups=[{"x": 180, "y": 38, "w": 420, "h": 232, "label": "Harness: step limit · permissions · tracing", "kind": "neutral"}],
     nodes=[
         {"id": "goal", "x": 15, "y": 125, "w": 135, "h": 60, "label": "Goal", "sub": "user's request", "kind": "green"},
         {"id": "model", "x": 205, "y": 125, "w": 150, "h": 60, "label": "Think", "sub": "model decides", "kind": "accent"},
         {"id": "tool", "x": 425, "y": 65, "w": 150, "h": 60, "label": "Act", "sub": "tool call", "kind": "teal"},
         {"id": "obs", "x": 425, "y": 190, "w": 150, "h": 60, "label": "Observe", "sub": "result into context", "kind": "sky"},
         {"id": "ans", "x": 625, "y": 125, "w": 125, "h": 60, "label": "Answer", "sub": "when done", "kind": "amber"},
     ],
     edges=[{"from": "goal", "to": "model"},
            {"from": "model", "to": "tool", "sides": ("t", "l"), "via": [(280, 95)]},
            {"from": "tool", "to": "obs", "sides": ("b", "t")},
            {"from": "obs", "to": "model", "sides": ("l", "b"), "via": [(280, 220)]},
            {"from": "model", "to": "ans", "sides": ("r", "l"), "label": "done?", "label_at": (395, 147)}],
     notes=[{"x": 380, "y": 288, "text": "Think → act → observe, repeated. Everything else in the course makes this loop reliable, safe and accountable."}])

spec("ch29-containment-ladder",
     title="The containment ladder",
     w=760, h=350,
     groups=[{"x": 470, "y": 40, "w": 278, "h": 262, "label": "Side controls — any rung", "kind": "teal"}],
     nodes=[
         {"id": "l3", "x": 20, "y": 55, "w": 210, "h": 50, "label": "L3 · Autonomous", "sub": "acts on its own", "kind": "accent"},
         {"id": "l2", "x": 85, "y": 125, "w": 210, "h": 50, "label": "L2 · Act with approval", "sub": "human approves each", "kind": "sky"},
         {"id": "l1", "x": 150, "y": 195, "w": 210, "h": 50, "label": "L1 · Suggest only", "sub": "no actions", "kind": "amber"},
         {"id": "l0", "x": 215, "y": 265, "w": 210, "h": 50, "label": "L0 · Stopped", "sub": "fallback serves", "kind": "red"},
         {"id": "c1", "x": 490, "y": 70, "w": 238, "h": 44, "label": "Pause action queues", "kind": "neutral"},
         {"id": "c2", "x": 490, "y": 126, "w": 238, "h": 44, "label": "Freeze write tools at gateway", "kind": "neutral"},
         {"id": "c3", "x": 490, "y": 182, "w": 238, "h": 44, "label": "Revoke agent credentials", "kind": "neutral"},
         {"id": "c4", "x": 490, "y": 238, "w": 238, "h": 44, "label": "Route slice to fallback", "kind": "neutral"},
     ],
     edges=[{"from": "l3", "to": "l2", "start": (50, 105), "via": [(50, 150)], "end": (83, 150)},
            {"from": "l2", "to": "l1", "start": (115, 175), "via": [(115, 220)], "end": (148, 220)},
            {"from": "l1", "to": "l0", "start": (180, 245), "via": [(180, 290)], "end": (213, 290)}],
     notes=[{"x": 245, "y": 80, "text": "step down before diagnosing", "anchor": "start"},
            {"x": 20, "y": 334, "text": "Recovery climbs back one rung at a time, with a named approver at each rung.", "anchor": "start"}])

_lanes = ["Model", "Prompt", "Harness", "Tools", "Data"]
_marks = [(0, 180, "model pinned"), (3, 290, "CHG-14 schema"), (2, 410, "CHG-16 effort"),
          (1, 562, "CHG-17 tone line"), (4, 650, "index rebuild")]
_bn, _bnotes = [], []
for k, name in enumerate(_lanes):
    _bnotes.append({"x": 20, "y": 62 + k * 38, "text": name, "anchor": "start", "cls": "dg-t"})
for lane, x, lab in _marks:
    _bn.append({"id": f"m{lane}", "x": x - 62, "y": 50 + lane * 38, "w": 124, "h": 26, "sub": lab,
                "kind": "accent", "rx": 13, "solid": True})
_braw = [f'<line x1="100" y1="{50 + k * 38 + 13}" x2="745" y2="{50 + k * 38 + 13}" class="dg-e" stroke-dasharray="2 5" opacity="0.45"/>' for k in range(5)]
for x, lab in ((488, "slice A worse"), (722, "slice B worse")):
    _braw.append(f'<line x1="{x}" y1="40" x2="{x}" y2="240" style="stroke:#ef4444" stroke-width="1.8" stroke-dasharray="6 4"/>')
    _bnotes.append({"x": min(x, 705), "y": 254, "text": lab, "anchor": "middle"})
_bn += [
    {"id": "r1", "x": 15, "y": 275, "w": 235, "h": 52, "label": "Revert CHG-16", "sub": "slice A restored, 5 of 5 trials", "kind": "green"},
    {"id": "r2", "x": 262, "y": 275, "w": 235, "h": 52, "label": "Revert index", "sub": "slice B restored, 5 of 5 trials", "kind": "green"},
    {"id": "r3", "x": 509, "y": 275, "w": 235, "h": 52, "label": "Revert CHG-17", "sub": "no change → not the cause", "kind": "neutral"},
]
spec("ch29-bisect",
     title="Bisecting the change ledger",
     desc="Five change lanes on a timeline with two symptom onsets in different slices; replaying traces with each change reverted shows two independent causes.",
     w=760, h=345, nodes=_bn, raw=_braw, notes=_bnotes)

# ---------------------------------------------------------------- ch30
spec("ch30-rescue-timeline",
     title="The 90-day rescue",
     w=760, h=250,
     nodes=[
         {"id": "p0", "x": 8, "y": 45, "w": 110, "h": 160, "label": "Triage", "sub": "week 0\ncontain if needed\nfreeze features\nname an owner", "kind": "red"},
         {"id": "p1", "x": 136, "y": 45, "w": 155, "h": 160, "label": "See it", "sub": "days 1–30\ninstrument + ledger\nbaseline 3 numbers\n50–100 failures\nerror analysis", "kind": "sky"},
         {"id": "p2", "x": 309, "y": 45, "w": 155, "h": 160, "label": "Fix what matters", "sub": "days 31–60\neval suite from failures\ntop 3 failure modes\nsimplify\nre-baseline", "kind": "accent"},
         {"id": "p3", "x": 482, "y": 45, "w": 155, "h": 160, "label": "Make it operable", "sub": "days 61–90\nCI gates + canary\nrunbook + kill switch\non-call owner", "kind": "teal"},
         {"id": "p4", "x": 655, "y": 75, "w": 97, "h": 100, "label": "Decide", "sub": "keep\nrebuild\nretire", "kind": "amber"},
     ],
     edges=chain(["p0", "p1", "p2", "p3", "p4"]),
     notes=[{"x": 380, "y": 232, "text": "No fix ships without an eval run before and after it."}])

spec("ch30-error-analysis",
     title="Error analysis in five moves",
     w=760, h=170,
     nodes=row(["s", "n", "c", "k", "t"], 45, 70, x0=11, w=130, gap=22,
               kinds=["neutral", "sky", "accent", "purple", "green"],
               labels=["Sample", "Open-code", "Cluster", "Count", "Pick top 3"],
               subs=["~100 transcripts", "first thing\nthat went wrong", "6–12 named\nfailure modes", "frequency ×\nimpact", "trace each\nto a layer"]),
     edges=chain(["s", "n", "c", "k", "t"]),
     notes=[{"x": 380, "y": 148, "text": "Plain-language notes first, categories second — the clusters tell you which graders to build."}])

_rungs = [("1 · Reshape or remove tools", "green"), ("2 · Move fixed steps into code", "green"),
          ("3 · Fix context and data", "teal"), ("4 · Add boundaries, guardrails", "teal"),
          ("5 · Change the prompt", "amber"), ("6 · Change the model", "red")]
spec("ch30-fix-ladder",
     title="The fix ladder",
     w=760, h=340,
     nodes=[{"id": f"r{k}", "x": 15 + k * 85, "y": 48 + k * 46, "w": 260, "h": 38, "label": lab, "kind": kind}
            for k, (lab, kind) in enumerate(_rungs)],
     notes=[{"x": 300, "y": 67, "text": "start here — most structural, cheapest, survives model changes", "anchor": "start"},
            {"x": 428, "y": 297, "text": "last resort — changes everything at once", "anchor": "end"}])

# ---------------------------------------------------------------- ch31
_layers = [("1 · Identity & managed policy", "SSO · approved models via gateway · settings users can't override", "accent"),
           ("2 · Permission mode", "least privilege by default · autonomy earned per repository", "accent"),
           ("3 · Sandbox", "filesystem + network isolation · VMs for untrusted code", "sky"),
           ("4 · Hooks & policy", "block production targets · audit config changes · MCP allowlist", "sky"),
           ("5 · Git & review", "branches only · labeled agent PRs · required human review", "teal"),
           ("6 · CI gates", "tests · SAST · secret, dependency and licence scans · evals", "teal"),
           ("7 · Deployment gates", "pipeline only · human approval · no agent production credentials", "green")]
spec("ch31-control-layers",
     title="Control layers for coding agents",
     w=760, h=395,
     nodes=[{"id": f"L{k}", "x": 15, "y": 45 + k * 46, "w": 600, "h": 42, "label": lab, "sub": sub, "kind": kind}
            for k, (lab, sub, kind) in enumerate(_layers)]
     + [{"id": "tel", "x": 632, "y": 45, "w": 113, "h": 318, "label": "Telemetry\n& audit",
         "sub": "native OTel\nhook decisions\nteam + cost\ncentre\nsession links\non commits", "kind": "purple"}],
     notes=[{"x": 380, "y": 382, "text": "Each layer assumes the one above it can fail. The boundary is the environment, not the prompt."}])

spec("ch31-environments",
     title="Where coding agents may reach",
     w=760, h=300,
     groups=[{"x": 8, "y": 38, "w": 372, "h": 118, "label": "Agent sessions run here", "kind": "accent"}],
     nodes=[
         {"id": "dev", "x": 22, "y": 70, "w": 165, "h": 70, "label": "Developer sandbox", "sub": "synthetic / masked data", "kind": "sky"},
         {"id": "ci", "x": 202, "y": 70, "w": 165, "h": 70, "label": "CI runners", "sub": "test data · PR-only token", "kind": "sky"},
         {"id": "stg", "x": 405, "y": 70, "w": 160, "h": 70, "label": "Staging", "sub": "pipeline only", "kind": "amber"},
         {"id": "prd", "x": 585, "y": 70, "w": 160, "h": 70, "label": "Production", "sub": "pipeline + human approval", "kind": "red"},
         {"id": "pr", "x": 110, "y": 200, "w": 200, "h": 60, "label": "Pull request", "sub": "review + CI gates", "kind": "teal"},
         {"id": "pipe", "x": 405, "y": 200, "w": 340, "h": 60, "label": "Deployment pipeline", "sub": "approvals, change record", "kind": "green"},
     ],
     edges=[{"from": "ci", "to": "pr", "sides": ("b", "t"), "start": (284, 140), "end": (250, 200)},
            {"from": "dev", "to": "pr", "sides": ("b", "t"), "start": (104, 140), "end": (170, 200)},
            {"from": "pr", "to": "pipe", "label": "merge"},
            {"from": "pipe", "to": "stg", "start": (485, 200), "end": (485, 140)},
            {"from": "pipe", "to": "prd", "start": (665, 200), "end": (665, 140)}],
     raw=['<line x1="390" y1="40" x2="390" y2="160" style="stroke:#ef4444" stroke-width="2" stroke-dasharray="6 4"/>'],
     notes=[{"x": 390, "y": 176, "text": "agent reach ends here"},
            {"x": 380, "y": 288, "text": "No agent session holds staging or production credentials."}])

# ---------------------------------------------------------------- hero visuals for existing chapters
spec("ch03-pattern-picker",
     title="Choosing an agent pattern",
     w=760, h=330,
     nodes=[
         {"id": "q1", "x": 15, "y": 45, "w": 240, "h": 56, "label": "Steps known in advance?", "kind": "amber"},
         {"id": "wf", "x": 330, "y": 45, "w": 230, "h": 56, "label": "Fixed workflow", "sub": "code calls the model at set points", "kind": "green"},
         {"id": "q2", "x": 15, "y": 140, "w": 240, "h": 56, "label": "Plan should be reviewed first?", "kind": "amber"},
         {"id": "pe", "x": 330, "y": 140, "w": 230, "h": 56, "label": "Plan-and-execute", "sub": "reviewable plan, then steps", "kind": "teal"},
         {"id": "sa", "x": 15, "y": 235, "w": 240, "h": 56, "label": "One agent + tools", "sub": "ReAct — the default", "kind": "accent"},
         {"id": "q3", "x": 330, "y": 235, "w": 230, "h": 56, "label": "Measurably fails alone?", "kind": "amber"},
         {"id": "ma", "x": 600, "y": 235, "w": 150, "h": 56, "label": "Multi-agent", "sub": "supervisor + specialists", "kind": "purple"},
     ],
     edges=[{"from": "q1", "to": "wf", "label": "yes"}, {"from": "q1", "to": "q2", "label": "no", "label_at": (282, 125)},
            {"from": "q2", "to": "pe", "label": "yes"}, {"from": "q2", "to": "sa", "label": "no", "label_at": (282, 220)},
            {"from": "sa", "to": "q3"}, {"from": "q3", "to": "ma", "label": "yes"}],
     notes=[{"x": 380, "y": 318, "text": "Add reflection or human approval to any of these where quality or risk demands it."}])
SPECS["ch03-pattern-picker"]["edges"][1]["label_at"] = (150, 125)
SPECS["ch03-pattern-picker"]["edges"][3]["label_at"] = (150, 220)
SPECS["ch03-pattern-picker"]["edges"][1]["sides"] = ("b", "t")
SPECS["ch03-pattern-picker"]["edges"][3]["sides"] = ("b", "t")

spec("ch11-graph-vs-vector",
     title="Vector search vs graph traversal",
     w=760, h=320,
     groups=[{"x": 8, "y": 38, "w": 300, "h": 250, "label": "Vector search: similar text", "kind": "sky"},
             {"x": 325, "y": 38, "w": 427, "h": 250, "label": "Graph: connected facts", "kind": "teal"}],
     nodes=[
         {"id": "q", "x": 28, "y": 70, "w": 260, "h": 40, "label": "\"director conflicts?\"", "kind": "neutral"},
         {"id": "c1", "x": 28, "y": 140, "w": 260, "h": 36, "sub": "policy §4.2 on related parties", "kind": "sky"},
         {"id": "c2", "x": 28, "y": 186, "w": 260, "h": 36, "sub": "news: director appointed", "kind": "sky"},
         {"id": "c3", "x": 28, "y": 232, "w": 260, "h": 36, "sub": "FAQ: conflict of interest", "kind": "sky"},
         {"id": "b", "x": 345, "y": 80, "w": 150, "h": 48, "label": "Borrower A", "kind": "accent"},
         {"id": "d", "x": 585, "y": 80, "w": 150, "h": 48, "label": "Director X", "kind": "accent"},
         {"id": "co", "x": 585, "y": 205, "w": 150, "h": 48, "label": "Company B", "kind": "accent"},
         {"id": "ac", "x": 345, "y": 205, "w": 150, "h": 48, "label": "Account 77", "sub": "NPA", "kind": "red"},
     ],
     edges=[{"from": "q", "to": "c1", "sides": ("b", "t"), "dashed": True},
            {"from": "b", "to": "d", "label": "has director"},
            {"from": "d", "to": "co", "label": "directs", "label_at": (630, 170)},
            {"from": "co", "to": "ac", "label": "holds"}],
     notes=[{"x": 160, "y": 305, "text": "returns passages that sound related"},
            {"x": 540, "y": 305, "text": "two hops: a shared director with a defaulted account"}])

spec("ch12-router",
     title="A knowledge router",
     w=760, h=320,
     nodes=[
         {"id": "q", "x": 15, "y": 130, "w": 130, "h": 60, "label": "Question", "kind": "neutral"},
         {"id": "r", "x": 185, "y": 110, "w": 150, "h": 100, "label": "Router", "sub": "rules first,\nmodel for the\nambiguous ones", "kind": "amber"},
         {"id": "s1", "x": 420, "y": 40, "w": 325, "h": 54, "label": "Documents (RAG)", "sub": "What is the late-fee policy?", "kind": "sky"},
         {"id": "s2", "x": 420, "y": 106, "w": 325, "h": 54, "label": "Knowledge graph", "sub": "Shared directors with defaulters?", "kind": "teal"},
         {"id": "s3", "x": 420, "y": 172, "w": 325, "h": 54, "label": "SQL / semantic layer", "sub": "Total exposure for customer X?", "kind": "accent"},
         {"id": "s4", "x": 420, "y": 238, "w": 325, "h": 54, "label": "Live APIs", "sub": "Is the card blocked right now?", "kind": "purple"},
         {"id": "sc", "x": 185, "y": 245, "w": 150, "h": 50, "label": "Self-check", "sub": "empty? contradictory?", "kind": "red"},
     ],
     edges=[{"from": "q", "to": "r"},
            {"from": "r", "to": "s1", "sides": ("r", "l"), "via": [(378, 160), (378, 67)]},
            {"from": "r", "to": "s2", "sides": ("r", "l"), "via": [(378, 160), (378, 133)]},
            {"from": "r", "to": "s3", "sides": ("r", "l"), "via": [(378, 160), (378, 199)]},
            {"from": "r", "to": "s4", "sides": ("r", "l"), "via": [(378, 160), (378, 265)]},
            {"from": "sc", "to": "r", "sides": ("t", "b"), "dashed": True, "label": "retry another source", "label_at": (100, 274)}])

spec("ch13-tool-anatomy",
     title="Anatomy of a well-designed tool",
     w=760, h=300,
     groups=[{"x": 235, "y": 38, "w": 300, "h": 224, "label": "Tool contract", "kind": "teal"}],
     nodes=[
         {"id": "m", "x": 15, "y": 120, "w": 170, "h": 60, "label": "Model", "sub": "proposes a call", "kind": "accent"},
         {"id": "t1", "x": 250, "y": 62, "w": 270, "h": 34, "sub": "name: create_dispute_case — one job", "kind": "teal"},
         {"id": "t2", "x": 250, "y": 102, "w": 270, "h": 34, "sub": "description: when to use, when not", "kind": "teal"},
         {"id": "t3", "x": 250, "y": 142, "w": 270, "h": 34, "sub": "inputs: typed, enums, required", "kind": "teal"},
         {"id": "t4", "x": 250, "y": 182, "w": 270, "h": 34, "sub": "idempotency key for every write", "kind": "teal"},
         {"id": "t5", "x": 250, "y": 222, "w": 270, "h": 34, "sub": "result: compact, explicit errors", "kind": "teal"},
         {"id": "sys", "x": 585, "y": 120, "w": 160, "h": 60, "label": "Case system", "sub": "system of record", "kind": "neutral"},
     ],
     edges=[{"from": "m", "to": "t3", "start": (185, 150), "end": (235, 150)},
            {"from": "t3", "to": "sys", "start": (535, 150), "end": (585, 150)}],
     notes=[{"x": 380, "y": 285, "text": "Validate at the boundary in both directions — arguments going in, results coming back."}])

_ag = [("a1", "Agent 1"), ("a2", "Agent 2"), ("a3", "Agent 3")]
_sy = [("y1", "Core banking"), ("y2", "CRM"), ("y3", "Data platform")]
_gn = []
for k, (i, lab) in enumerate(_ag):
    _gn.append({"id": "L" + i, "x": 25, "y": 75 + k * 65, "w": 95, "h": 42, "label": lab, "kind": "accent"})
    _gn.append({"id": "R" + i, "x": 345, "y": 75 + k * 65, "w": 95, "h": 42, "label": lab, "kind": "accent"})
for k, (i, lab) in enumerate(_sy):
    _gn.append({"id": "L" + i, "x": 190, "y": 75 + k * 65, "w": 120, "h": 42, "sub": lab, "kind": "neutral"})
    _gn.append({"id": "R" + i, "x": 625, "y": 75 + k * 65, "w": 120, "h": 42, "sub": lab, "kind": "neutral"})
_gn.append({"id": "gw", "x": 480, "y": 75, "w": 110, "h": 172, "label": "MCP\ngateway", "sub": "authn · authz\naudit · limits", "kind": "amber"})
spec("ch14-gateway",
     title="From N×M integrations to N+M through a gateway",
     w=760, h=300,
     groups=[{"x": 8, "y": 38, "w": 315, "h": 230, "label": "Without a protocol", "kind": "red"},
             {"x": 333, "y": 38, "w": 420, "h": 230, "label": "MCP behind a gateway", "kind": "green"}],
     nodes=_gn,
     edges=[{"from": "L" + a, "to": "L" + y, "noarrow": True} for a, _ in _ag for y, _ in _sy]
     + [{"from": "R" + a, "to": "gw"} for a, _ in _ag] + [{"from": "gw", "to": "R" + y} for y, _ in _sy],
     notes=[{"x": 165, "y": 286, "text": "N × M custom integrations"},
            {"x": 543, "y": 286, "text": "N + M, every call checked and logged"}])

spec("ch19-layers",
     title="Layered defense for agents",
     w=760, h=290,
     nodes=row(["i", "a", "p", "t", "o"], 110, 72, x0=11, w=130, gap=22,
               kinds=["sky", "accent", "amber", "teal", "sky"],
               labels=["Input checks", "Agent", "Policy check", "Scoped tools", "Output checks"],
               subs=["injection, PII", "own identity,\nleast privilege", "every tool call,\noutside the model", "narrow systems\naccess", "leakage, policy"])
     + [{"id": "u", "x": 138, "y": 30, "w": 180, "h": 40, "sub": "untrusted web, docs, email", "kind": "red"},
        {"id": "log", "x": 11, "y": 218, "w": 738, "h": 40, "label": "Logging and audit across every layer", "kind": "purple"}],
     edges=chain(["i", "a", "p", "t", "o"]) + [{"from": "u", "to": "a", "sides": ("b", "t"), "dashed": True, "kind": "red"}],
     notes=[{"x": 380, "y": 280, "text": "No single layer stops prompt injection — limit what a fooled agent can do."}])

_rg = [("Assist", "agent helps,\nperson does", 70, "neutral"), ("Suggest", "agent proposes,\nperson decides", 100, "sky"),
       ("Execute with approval", "acts after\napproval", 130, "amber"), ("Autonomous", "acts alone,\naudited", 160, "accent")]
_rn = [{"id": f"g{k}", "x": 15 + k * 186, "y": 220 - h, "w": 170, "h": h, "label": lab, "sub": sub, "kind": kind}
       for k, (lab, sub, h, kind) in enumerate(_rg)]
_rn += [{"id": "e1", "x": 201, "y": 245, "w": 170, "h": 40, "sub": "draft a recommendation", "kind": "neutral"},
        {"id": "e2", "x": 387, "y": 245, "w": 170, "h": 40, "sub": "move money", "kind": "red"},
        {"id": "e3", "x": 573, "y": 245, "w": 170, "h": 40, "sub": "read & summarize", "kind": "neutral"}]
spec("ch20-ladder",
     title="The autonomy ladder, assigned per action",
     w=760, h=300, nodes=_rn,
     notes=[{"x": 100, "y": 265, "text": "example actions →", "anchor": "middle"},
            {"x": 380, "y": 40, "text": "more autonomy →", "cls": "dg-t"}])

_fam = [("Reasoning", "accent", ["wrong tool", "infinite loop"]),
        ("Tool", "teal", ["timeout", "partial failure", "bad tool output"]),
        ("Context & memory", "sky", ["overflow", "bad retrieval", "stale memory"]),
        ("Coordination", "purple", ["disagreement", "cascading failure"]),
        ("Infrastructure", "amber", ["provider outage", "fallback behavior"])]
_tn = []
for c, (fam, kind, modes) in enumerate(_fam):
    x = 8 + c * 150
    _tn.append({"id": f"f{c}", "x": x, "y": 45, "w": 140, "h": 44, "label": fam, "kind": kind})
    for r, mode in enumerate(modes):
        _tn.append({"id": f"f{c}m{r}", "x": x, "y": 104 + r * 48, "w": 140, "h": 38, "sub": mode, "kind": kind, "dashed": True})
spec("ch25-taxonomy",
     title="Five families of agent failure",
     w=760, h=290, nodes=_tn,
     notes=[{"x": 380, "y": 268, "text": "Mitigations: retry · circuit breaker · timeout · fallback · graceful degradation · kill switch"}])

_dg = [("Orchestration", "accent", ["Workflow vs agent", "Single vs multi-agent", "Sync vs async"]),
       ("Knowledge", "teal", ["RAG vs GraphRAG", "Vector DB vs graph", "SQL vs vector"]),
       ("Integration", "amber", ["MCP vs direct API"]),
       ("State", "purple", ["Stateless vs stateful", "Short vs long memory"])]
_dgg, _dgn = [], []
for k, (name, kind, items) in enumerate(_dg):
    gx, gy = 10 + (k % 2) * 375, 40 + (k // 2) * 135
    _dgg.append({"x": gx, "y": gy, "w": 362, "h": 122 if k < 2 else 82, "label": name, "kind": kind})
    for j, it in enumerate(items):
        _dgn.append({"id": f"d{k}{j}", "x": gx + 14 + (j % 2) * 170, "y": gy + 32 + (j // 2) * 44, "w": 160, "h": 36,
                     "sub": it, "kind": kind})
spec("ch27-decision-map",
     title="The nine architecture decisions",
     w=760, h=290, groups=_dgg, nodes=_dgn,
     notes=[{"x": 380, "y": 278, "text": "Each decision: a table, a committed verdict, and the chapter where the reasoning lives."}])

_jobs = [("Orchestration", "LangGraph · Google ADK\nOpenAI Agents SDK", "accent"),
         ("Multi-agent", "Microsoft Agent Framework\nCrewAI", "purple"),
         ("Observability", "OTel GenAI · Langfuse\nPhoenix · APM vendors", "teal"),
         ("Evals", "LangSmith · Braintrust\nDeepEval · Inspect", "green"),
         ("Knowledge", "vector DBs · graph DBs\nrerankers", "sky"),
         ("Protocols", "MCP · A2A\ngateways", "amber"),
         ("Coding agents", "Claude Code · Codex\nCopilot · Cursor", "red"),
         ("Models", "frontier APIs\nopen weights · routers", "neutral")]
spec("ch28-landscape",
     title="The ecosystem by job",
     w=760, h=280,
     nodes=[{"id": f"j{k}", "x": 10 + (k % 4) * 187, "y": 45 + (k // 4) * 100, "w": 175, "h": 88,
             "label": name, "sub": sub, "kind": kind} for k, (name, sub, kind) in enumerate(_jobs)],
     notes=[{"x": 380, "y": 262, "text": "Names change every quarter — place any new tool by the job it does; the Radar records our stance."}])

# ================================================================ Modules I–K (Dec 2026, release 3.1)
spec("ch32-inference-anatomy",
     title="Anatomy of an inference request",
     w=760, h=300,
     nodes=[
         {"id": "q", "x": 10, "y": 60, "w": 120, "h": 60, "label": "Queue", "sub": "admission control", "kind": "neutral"},
         {"id": "pf", "x": 160, "y": 60, "w": 170, "h": 60, "label": "Prefill", "sub": "compute-bound · fills KV", "kind": "amber"},
         {"id": "kv", "x": 160, "y": 170, "w": 170, "h": 60, "label": "KV cache", "sub": "paged · prefix-shared", "kind": "purple"},
         {"id": "dc", "x": 360, "y": 60, "w": 190, "h": 60, "label": "Decode steps", "sub": "bandwidth-bound · 1 token/seq", "kind": "sky"},
         {"id": "sch", "x": 360, "y": 170, "w": 190, "h": 60, "label": "Scheduler", "sub": "continuous batching", "kind": "teal"},
         {"id": "out", "x": 580, "y": 60, "w": 170, "h": 60, "label": "Streamed tokens", "sub": "to the user", "kind": "green"},
     ],
     edges=[{"from": "q", "to": "pf"}, {"from": "pf", "to": "dc"}, {"from": "dc", "to": "out"},
            {"from": "pf", "to": "kv", "sides": ("b", "t"), "dashed": True},
            {"from": "kv", "to": "sch", "dashed": True},
            {"from": "sch", "to": "dc", "start": (500, 170), "end": (500, 120)}],
     raw=['<path d="M 10 140 L 330 140" style="stroke:#f59e0b" stroke-width="3" fill="none"/>',
          '<path d="M 360 140 L 750 140" style="stroke:#0ea5e9" stroke-width="3" fill="none"/>'],
     notes=[{"x": 170, "y": 155, "text": "TTFT = queue + prefill"},
            {"x": 640, "y": 155, "text": "TPOT = one decode step"},
            {"x": 380, "y": 275, "text": "Batching amortizes each read of the weights over every sequence in the step."}])

_layers33 = [("Business outcome", "disputes resolved correctly, rework", "green"),
             ("Outcome correctness", "final state matches expected · pass^k", "teal"),
             ("Groundedness", "claims supported by sources · citations", "accent"),
             ("Retrieval", "precision@k · recall@k · freshness · permissions", "sky"),
             ("Tool selection & arguments", "right tool · right parameters", "purple"),
             ("Execution success", "no crash, valid output — health only", "neutral")]
spec("ch33-eval-stack",
     title="The evaluation stack",
     w=760, h=330,
     nodes=[{"id": f"e{k}", "x": 15 + k * 14, "y": 40 + k * 44, "w": 470 - k * 28, "h": 38, "label": lab, "sub": "", "kind": kind}
            for k, (lab, sub, kind) in enumerate(_layers33)]
     + [{"id": "src1", "x": 540, "y": 50, "w": 205, "h": 56, "label": "Offline suites", "sub": "versioned, held-out", "kind": "neutral"},
        {"id": "src2", "x": 540, "y": 130, "w": 205, "h": 56, "label": "Online sampling", "sub": "judges + user signals", "kind": "neutral"},
        {"id": "src3", "x": 540, "y": 210, "w": 205, "h": 56, "label": "Human review", "sub": "calibrates the judges", "kind": "neutral"}],
     notes=[{"x": 250, "y": 314, "text": "Measure every layer on the same runs — then you know which to fix."}])
for k, (lab, sub, kind) in enumerate(_layers33):
    SPECS["ch33-eval-stack"]["nodes"][k]["label"] = lab
    SPECS["ch33-eval-stack"]["nodes"][k]["sub"] = sub
    SPECS["ch33-eval-stack"]["nodes"][k]["h"] = 40

spec("ch34-voice-pipeline",
     title="The streaming voice pipeline",
     w=760, h=300,
     nodes=row(["tel", "vad", "asr", "ag", "tts"], 70, 72, x0=10, w=135, gap=14,
               kinds=["neutral", "amber", "sky", "accent", "teal"],
               labels=["Telephony", "VAD + end of turn", "Streaming ASR", "Agent + tools", "Streaming TTS"],
               subs=["SIP / WebRTC\n50–100 ms", "silence + words\n200–400 ms", "code-switch\n100–200 ms", "LLM TTFT\n200–400 ms", "first audio\n100–200 ms"])
     + [{"id": "back", "x": 10, "y": 200, "w": 135, "h": 50, "label": "Caller hears", "sub": "~0.7–1.4 s p95", "kind": "green"},
        {"id": "barge", "x": 455, "y": 200, "w": 295, "h": 50, "label": "Barge-in", "sub": "caller speaks → stop TTS ≤ 200 ms", "kind": "red"}],
     edges=chain(["tel", "vad", "asr", "ag", "tts"]) +
           [{"from": "tts", "to": "back", "start": (677, 142), "via": [(677, 180), (77, 180)], "end": (77, 200)},
            {"from": "barge", "to": "tts", "start": (700, 200), "end": (700, 142), "dashed": True, "kind": "red"}],
     notes=[{"x": 380, "y": 280, "text": "Stream every stage and start the next on partial results."}])

spec("ch35-doc-pipeline",
     title="Multimodal document pipeline with provenance",
     w=760, h=260,
     nodes=row(["cls", "ocr", "vlm", "val", "use"], 60, 80, x0=10, w=135, gap=14,
               kinds=["neutral", "sky", "purple", "amber", "green"],
               labels=["Classify", "OCR + layout", "VLM structure", "Validate", "Use"],
               subs=["page types", "exact characters\n+ coordinates", "tables, charts\nunits, periods", "footing · units\nreconcile to SQL", "agent / report\nwith citations"])
     + [{"id": "rev", "x": 454, "y": 175, "w": 135, "h": 46, "label": "Review queue", "sub": "low confidence", "kind": "red"}],
     edges=chain(["cls", "ocr", "vlm", "val", "use"]) + [{"from": "val", "to": "rev", "sides": ("b", "t"), "dashed": True}],
     notes=[{"x": 200, "y": 200, "text": "every value keeps: document · page · box · method", "anchor": "middle"},
            {"x": 380, "y": 248, "text": "Extraction is a measurement — validate it before anything uses it."}])

spec("ch36-platform",
     title="Enterprise agent platform: control plane and data plane",
     w=760, h=400,
     groups=[{"x": 8, "y": 36, "w": 744, "h": 96, "label": "Control plane — changes slowly", "kind": "purple"},
             {"x": 8, "y": 148, "w": 744, "h": 190, "label": "Data plane — a cell (repeated per risk tier)", "kind": "teal"}],
     nodes=row(["reg", "pol", "idn", "lc", "bud"], 62, 52, x0=22, w=134, gap=12,
               kinds=["purple"] * 5,
               labels=["Registry", "Policy as code", "Identity", "Lifecycle", "Budgets"],
               subs=["owners · tiers", "versioned, tested", "agent NHIs", "versions · gates", "quotas · chargeback"])
     + row(["ag", "rt", "mg", "tg"], 178, 58, x0=22, w=172, gap=12, kinds=["teal"] * 4,
           labels=["Agent gateway", "Agent runtime", "Model gateway", "Tool / MCP gateway"],
           subs=["authN/Z · routing", "isolated · checkpointed", "routing · pinned", "policy · audit"])
     + row(["mem", "evs", "obs", "know"], 258, 58, x0=22, w=172, gap=12, kinds=["sky"] * 4,
           labels=["Memory", "Evaluation", "Observability", "Knowledge"],
           subs=["governed, per tenant", "gates · online", "traces · ledger", "RAG · graph · SQL"]),
     notes=[{"x": 380, "y": 360, "text": "Data plane caches configuration and keeps serving if the control plane is down."},
            {"x": 380, "y": 382, "text": "Business-unit teams build agents through golden-path templates and self-service onboarding."}])

spec("ch37-threat-model",
     title="Trust boundaries for a banking agent",
     w=760, h=330,
     groups=[{"x": 8, "y": 36, "w": 210, "h": 270, "label": "Untrusted inputs", "kind": "red"},
             {"x": 470, "y": 36, "w": 282, "h": 270, "label": "Protected assets", "kind": "green"}],
     nodes=[{"id": f"u{k}", "x": 22, "y": 64 + k * 38, "w": 182, "h": 30, "sub": lab, "kind": "red"}
            for k, lab in enumerate(["user messages", "emails & web pages", "retrieved documents", "tool outputs", "other agents", "memory reads"])]
     + [{"id": "agent", "x": 250, "y": 140, "w": 140, "h": 70, "label": "Agent", "sub": "may be fooled", "kind": "accent"},
        {"id": "gw", "x": 400, "y": 90, "w": 60, "h": 170, "label": "Gate-\nway", "kind": "amber"},
        {"id": "a1", "x": 485, "y": 70, "w": 250, "h": 50, "label": "Customer data", "sub": "scoped token · masking", "kind": "green"},
        {"id": "a2", "x": 485, "y": 150, "w": 250, "h": 50, "label": "Payments", "sub": "own accounts · limits · approval", "kind": "green"},
        {"id": "a3", "x": 485, "y": 230, "w": 250, "h": 50, "label": "External network", "sub": "egress allowlist · DLP", "kind": "green"}],
     edges=[{"from": "u2", "to": "agent", "start": (204, 155), "end": (250, 160)},
            {"from": "u3", "to": "agent", "start": (204, 193), "end": (250, 185)},
            {"from": "agent", "to": "gw"},
            {"from": "gw", "to": "a1", "start": (460, 120), "end": (485, 95)},
            {"from": "gw", "to": "a2", "start": (460, 175), "end": (485, 175)},
            {"from": "gw", "to": "a3", "start": (460, 230), "end": (485, 255)}],
     notes=[{"x": 380, "y": 322, "text": "Content may influence what the agent proposes; only policy at the gateway decides what executes."}])

spec("ch38-cost-anatomy",
     title="Cost per successful task",
     w=760, h=280,
     nodes=[
         {"id": "c1", "x": 10, "y": 50, "w": 140, "h": 60, "label": "Calls per task", "sub": "steps, retries", "kind": "accent"},
         {"id": "c2", "x": 170, "y": 50, "w": 140, "h": 60, "label": "Tokens per call", "sub": "context size", "kind": "accent"},
         {"id": "c3", "x": 330, "y": 50, "w": 140, "h": 60, "label": "Price per token", "sub": "model, cache", "kind": "accent"},
         {"id": "c4", "x": 490, "y": 50, "w": 120, "h": 60, "label": "+ tools, infra", "sub": "+ human review", "kind": "neutral"},
         {"id": "c5", "x": 630, "y": 50, "w": 120, "h": 60, "label": "÷ success rate", "sub": "quality", "kind": "green"},
         {"id": "l1", "x": 10, "y": 170, "w": 140, "h": 56, "sub": "workflow steps,\ntyped retries", "kind": "teal"},
         {"id": "l2", "x": 170, "y": 170, "w": 140, "h": 56, "sub": "context budgets,\ncompression", "kind": "teal"},
         {"id": "l3", "x": 330, "y": 170, "w": 140, "h": 56, "sub": "routing, prefix\ncaching, batch", "kind": "teal"},
         {"id": "l4", "x": 490, "y": 170, "w": 120, "h": 56, "sub": "better tools,\nless review", "kind": "teal"},
         {"id": "l5", "x": 630, "y": 170, "w": 120, "h": 56, "sub": "evals raise\nsuccess", "kind": "teal"},
     ],
     edges=[{"from": f"l{k}", "to": f"c{k}", "sides": ("t", "b")} for k in range(1, 6)],
     notes=[{"x": 160, "y": 140, "text": "levers ↑", "cls": "dg-g"},
            {"x": 380, "y": 262, "text": "Success rate is in the denominator — quality work is cost work."}])

_lc = [("Prioritize", "agent-\nshaped?", "neutral"), ("Design", "criteria\nlocked", "sky"), ("Build + eval", "from prod\ndata", "accent"),
       ("Shadow", "real inputs,\nno action", "purple"), ("Go-live", "tiered\nsign-off", "amber"), ("Sustain", "autonomy\nrises", "teal"),
       ("Retire", "revoke,\narchive", "neutral")]
spec("ch39-lifecycle",
     title="Agent lifecycle with evidence gates",
     w=760, h=230,
     nodes=[{"id": f"s{k}", "x": 8 + k * 107, "y": 55, "w": 100, "h": 80, "label": lab, "sub": sub, "kind": kind}
            for k, (lab, sub, kind) in enumerate(_lc)],
     edges=chain([f"s{k}" for k in range(7)]),
     notes=[{"x": 380, "y": 170, "text": "Each arrow is a gate: evidence required scales with the risk tier (T1–T4)."},
            {"x": 380, "y": 195, "text": "Start access requests and security reviews on day one — that's where the time goes."}])

_fw = [("1 Clarify", "users, actions,\nconstraints"), ("2 Place", "workflow or\nagent?"), ("3 NFRs", "numbers +\nassumptions"),
       ("4 Architecture", "layers +\ndata flow"), ("5 Deep dives", "riskiest parts"), ("6 Failure", "containment,\nsecurity"),
       ("7 Size + cost", "tokens, GPUs,\n₹ per task"), ("8 Defend", "rejected\nalternatives")]
spec("ch40-design-framework",
     title="The 45-minute AI system design framework",
     w=760, h=250,
     nodes=[{"id": f"f{k}", "x": 10 + (k % 4) * 187, "y": 45 + (k // 4) * 95, "w": 172, "h": 76, "label": lab, "sub": sub,
             "kind": ["sky", "sky", "sky", "accent", "accent", "red", "amber", "green"][k]} for k, (lab, sub) in enumerate(_fw)],
     edges=chain([f"f{k}" for k in range(4)]) + [{"from": "f3", "to": "f4", "start": (682, 121), "via": [(682, 130), (96, 130)], "end": (96, 140)}]
     + chain([f"f{k}" for k in range(4, 8)]),
     notes=[{"x": 380, "y": 238, "text": "Decision first, then the reason, then what you rejected — and how it fails."}])

spec("ch41-case-map",
     title="Eight case studies and what they exercise",
     w=760, h=350,
     nodes=[{"id": f"k{k}", "x": 10 + (k % 4) * 187, "y": 45 + (k // 4) * 140, "w": 172, "h": 120, "label": lab, "sub": sub, "kind": kind}
            for k, (lab, sub, kind) in enumerate([
                ("1 Customer service", "10M customers\n5,000 sessions\nplatform · autonomy\nsizing · security", "accent"),
                ("2 Knowledge platform", "10M documents\npermission-aware\nretrieval · graph\nSQL · evaluation", "teal"),
                ("3 Real-time voice", "1,500 calls\nHindi-English\nlatency · GPUs\nstreaming · cost", "amber"),
                ("4 Financial ops", "autonomous ops\nwith approvals\nstate machine\nsagas · audit", "purple"),
                ("5 Healthcare", "prior authorization\nclinical safety\ncitations · PHI\nclinician sign-off", "sky"),
                ("6 Retail", "sale-day peak 20×\nlive price + stock\ncapacity · cost\ndegradation", "sky"),
                ("7 Telecom NOC", "live network\nblast radius\ntopology graph\nrunbook actions", "sky"),
                ("8 Capstone", "the complete AI\nplatform for a bank\nall eight areas\n90-minute mock", "green")])],
     notes=[{"x": 380, "y": 335, "text": "Banking cases on top, cross-industry below, then the capstone — design first, then compare."}])

spec("ch42-decision-loop",
     title="The decision lab loop",
     w=760, h=250,
     nodes=row(["r", "a", "t", "c"], 45, 64, x0=15, w=170, gap=20, kinds=["sky", "sky", "accent", "amber"],
               labels=["Requirements", "Alternatives", "Trade-offs", "Commit"],
               subs=["business + NFRs", "realistic options", "your analysis first", "choice + one-line why"])
     + [{"id": "cmp", "x": 585, "y": 160, "w": 170, "h": 64, "label": "Compare", "sub": "recommended design", "kind": "teal"},
        {"id": "st", "x": 395, "y": 160, "w": 170, "h": 64, "label": "Stress-test", "sub": "failures + follow-ups", "kind": "red"},
        {"id": "adr", "x": 205, "y": 160, "w": 170, "h": 64, "label": "Record", "sub": "ADR with triggers", "kind": "green"}],
     edges=chain(["r", "a", "t", "c"]) + [{"from": "c", "to": "cmp", "sides": ("b", "t")}] + chain(["cmp", "st", "adr"]))

spec("ch43-portfolio",
     title="From use cases to a funded portfolio",
     w=760, h=250,
     nodes=[
         {"id": "uc", "x": 10, "y": 85, "w": 140, "h": 70, "label": "Use cases", "sub": "tens to hundreds", "kind": "neutral"},
         {"id": "v", "x": 190, "y": 35, "w": 150, "h": 52, "label": "Value", "sub": "volume × value", "kind": "green"},
         {"id": "f", "x": 190, "y": 95, "w": 150, "h": 52, "label": "Feasibility", "sub": "data · process · shape", "kind": "sky"},
         {"id": "r", "x": 190, "y": 155, "w": 150, "h": 52, "label": "Risk tier", "sub": "T1–T4", "kind": "red"},
         {"id": "rm", "x": 380, "y": 85, "w": 170, "h": 70, "label": "Sequenced roadmap", "sub": "platform-building first", "kind": "accent"},
         {"id": "vt", "x": 590, "y": 85, "w": 160, "h": 70, "label": "Value tracked", "sub": "vs baseline, quarterly", "kind": "amber"},
     ],
     edges=[{"from": "uc", "to": "v"}, {"from": "uc", "to": "f"}, {"from": "uc", "to": "r"},
            {"from": "v", "to": "rm"}, {"from": "f", "to": "rm"}, {"from": "r", "to": "rm"}, {"from": "rm", "to": "vt"}],
     notes=[{"x": 380, "y": 235, "text": "The first use case pays for the platform; the portfolio pays back."}])

# ---------------------------------------------------------------- Release 3.2
spec("ch10-data-platform",
     title="Data platform for AI",
     w=760, h=390,
     groups=[{"x": 286, "y": 36, "w": 466, "h": 112, "label": "Lakehouse — Iceberg / Delta", "kind": "teal"}],
     nodes=[
         {"id": "src", "x": 10, "y": 62, "w": 120, "h": 76, "label": "15 sources", "sub": "core · CRM\ncards · docs", "kind": "neutral"},
         {"id": "ing", "x": 146, "y": 62, "w": 126, "h": 76, "label": "Ingestion", "sub": "CDC · events\nbatch\n+ data contracts", "kind": "amber"},
         {"id": "br", "x": 300, "y": 62, "w": 128, "h": 76, "label": "Bronze", "sub": "raw, as landed", "kind": "teal"},
         {"id": "si", "x": 456, "y": 62, "w": 128, "h": 76, "label": "Silver", "sub": "clean · conformed\none customer ID", "kind": "teal"},
         {"id": "go", "x": 612, "y": 62, "w": 128, "h": 76, "label": "Gold", "sub": "metrics · curated\ndocument sets", "kind": "teal"},
         {"id": "api", "x": 10, "y": 196, "w": 262, "h": 60, "label": "Live APIs", "sub": "balances, limits — exact now", "kind": "neutral"},
         {"id": "sem", "x": 300, "y": 196, "w": 140, "h": 60, "label": "Semantic layer", "sub": "metrics + RLS", "kind": "sky"},
         {"id": "fs", "x": 456, "y": 196, "w": 128, "h": 60, "label": "Feature store", "sub": "online + offline", "kind": "sky"},
         {"id": "idx", "x": 600, "y": 196, "w": 150, "h": 60, "label": "Indexes", "sub": "ACL metadata", "kind": "sky"},
         {"id": "ag", "x": 10, "y": 300, "w": 740, "h": 50, "label": "Agents and models", "sub": "permission-aware retrieval — entitlements checked at query time", "kind": "accent"},
     ],
     edges=chain(["src", "ing", "br", "si", "go"]) + [
         {"from": "src", "to": "api", "sides": ("b", "t"), "start": (70, 138), "end": (70, 196)},
         {"from": "go", "to": "sem", "start": (650, 138), "via": [(650, 172), (370, 172)], "end": (370, 196)},
         {"from": "go", "to": "fs", "start": (676, 138), "via": [(676, 180), (520, 180)], "end": (520, 196)},
         {"from": "go", "to": "idx", "start": (700, 138), "end": (700, 196)},
         {"from": "api", "to": "ag", "start": (141, 256), "end": (141, 300)},
         {"from": "sem", "to": "ag", "start": (370, 256), "end": (370, 300)},
         {"from": "fs", "to": "ag", "start": (520, 256), "end": (520, 300)},
         {"from": "idx", "to": "ag", "start": (675, 256), "end": (675, 300)},
     ],
     notes=[{"x": 380, "y": 372, "text": "Quality gates, lineage and freshness SLOs run at every layer. Copy to search and join; call live what must be exact."}])

_rel = [("Release manifest", "model · prompt\nconfig · tools/MCP\nindex · policy", "purple"),
        ("Offline eval gate", "regression suite\npass^k · safety\ncost · latency", "sky"),
        ("Shadow", "real inputs\noutputs compared\nno side effects", "teal"),
        ("Canary", "1% → 5% → 25%\nauto-rollback on\nguardrail metrics", "amber"),
        ("Full rollout", "monitor business\noutcomes", "green")]
spec("ch07-ai-release",
     title="Releasing a change to a running AI system",
     w=760, h=300,
     nodes=[{"id": f"r{k}", "x": 10 + k * 150, "y": 50, "w": 136, "h": 96, "label": lab, "sub": sub, "kind": kind}
            for k, (lab, sub, kind) in enumerate(_rel)]
     + [{"id": "rb", "x": 460, "y": 186, "w": 136, "h": 50, "label": "Rollback", "sub": "previous manifest", "kind": "red"},
        {"id": "led", "x": 10, "y": 186, "w": 430, "h": 50, "label": "Change ledger", "sub": "manifest ID on every trace and decision record", "kind": "neutral"}],
     edges=chain([f"r{k}" for k in range(5)]) + [
         {"from": "r3", "to": "rb", "sides": ("b", "t"), "dashed": True, "kind": "red"}],
     notes=[{"x": 380, "y": 270, "text": "Change one thing per release. A model upgrade never ships with a prompt or index change."}])

spec("ch37-delegation-chain",
     title="Delegation across an agent chain",
     w=760, h=360,
     nodes=row(["cu", "ba", "la", "gw", "cb"], 50, 60, x0=10, w=136, gap=14,
               kinds=["neutral", "accent", "accent", "amber", "green"],
               labels=["Customer", "Banking agent", "Loan agent", "Tool gateway", "Credit bureau"],
               subs=["logs in (OIDC)", "own workload ID", "own workload ID", "policy check", "external"])
     + row(["t1", "t2", "t3", "t4", "t5"], 160, 110, x0=10, w=136, gap=14,
           kinds=["sky", "sky", "sky", "amber", "green"],
           labels=["Session token", "Token A", "Token B", "Verifies", "Called with"],
           subs=["sub = customer\nscope: accounts,\nloans", "sub = customer\nact = banking\nscope: loans\naud = loan-svc",
                 "sub = customer\nact = loan ← bank\nscope: bureau.pull\naud = tool-gw",
                 "sub · full chain\naud · scope\nexpiry · consent", "bank's own\ncredential;\nchain logged"]),
     edges=chain(["cu", "ba", "la", "gw", "cb"]) + [
         {"from": f"{a}", "to": f"{b}", "sides": ("b", "t"), "dashed": True} for a, b in
         [("cu", "t1"), ("ba", "t2"), ("la", "t3"), ("gw", "t4"), ("cb", "t5")]],
     notes=[{"x": 380, "y": 305, "text": "Each hop is a token exchange (RFC 8693, delegation): scope only shrinks, audience is bound, tokens live minutes."},
            {"x": 380, "y": 330, "text": "Data access is authorized against the customer (sub), never the agent's own privileges."}])

# ---------------------------------------------------------------- Release 3.3
spec("ch18-agent-slos",
     title="Agent SLOs: available, fast and correct",
     w=760, h=330,
     groups=[{"x": 8, "y": 36, "w": 744, "h": 90, "label": "Correctness SLIs — can be failing while everything is green", "kind": "accent"},
             {"x": 8, "y": 140, "w": 744, "h": 90, "label": "Classic SLIs", "kind": "neutral"}],
     nodes=row(["ts", "tc", "gr", "ia"], 66, 50, x0=22, w=172, gap=12, kinds=["accent"] * 3 + ["red"],
               labels=["Task success", "Correct tool use", "Grounded answers", "Incorrect actions"],
               subs=["outcome state", "tool + arguments", "claims cited", "reversed · flagged"])
     + row(["av", "la", "es", "co"], 170, 50, x0=22, w=172, gap=12, kinds=["neutral", "neutral", "sky", "amber"],
           labels=["Availability", "Latency p95/p99", "Escalation band", "Cost per success"],
           subs=["non-error responses", "TTFT · first audio", "not too high or low", "₹ per good outcome"])
     + [{"id": "eb", "x": 22, "y": 252, "w": 716, "h": 50, "label": "Error budgets", "sub": "healthy → ship · burning → page · exhausted → freeze releases, lower autonomy", "kind": "green"}],
     notes=[{"x": 380, "y": 322, "text": "A 200 OK with a wrong answer is a bad event. Measure correctness on graded samples, per segment."}])
