#!/usr/bin/env python3
"""
Build script v2 for the Agentic AI Architect reader.

Layout: this file lives in reader/, chapter markdown lives in chapters/,
both siblings of the repo root. Run from anywhere as:
    pip install markdown beautifulsoup4
    python3 reader/build_reader_v2.py
Output (index.html, Agentic-AI-Reader.html) is always written to the repo
root, since that's what GitHub Pages serves.
Reuses the existing enhanced shell (sidebar, search, theme toggle, progress
tracking, Mermaid infra) extracted from the current index.html, and fixes/adds:
  - removes the duplicated chapter-meta-bar (the "two 5 min read" bug)
  - wraps standard chapter sections (Why the industry needed it, Worked example,
    Failure story, Design decisions, Trade-offs, Industry implementation,
    Hands-on lab, Architect's take, Governance & security lens,
    Interview-ready lines) in styled, icon-labelled callout cards
  - renders ```mermaid fenced blocks as live diagrams inside the existing
    .visual-diagram-card / .mermaid structure
  - styles remaining ```text ASCII diagrams as clean diagram boxes instead of
    code snippets
  - renders "Interview-ready lines" as quote chips instead of a plain list
"""
import glob
import html
import json
import os
import re

import argparse

try:
    import markdown
    from bs4 import BeautifulSoup, NavigableString
except ModuleNotFoundError:
    markdown = None  # A catalog-only rebuild reuses the rendered chapter HTML.

# Repo layout: this script lives in reader/, chapter markdown lives in
# chapters/, both siblings of the repo root where index.html is published
# (GitHub Pages serves the root, so the built HTML must land there).
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
CHAPTERS_DIR = os.path.join(REPO_ROOT, "chapters")

# (file, nav label, title, module, stable-id). The stable id is the URL hash
# and the key for saved progress, so inserting chapters never breaks links.
CHAPTER_ORDER = [
    ("00-CURRICULUM.md", "Overview", "Curriculum Overview", "Start Here", "overview"),
    ("whats-new.md", "What's New", "What's New in the Course", "Start Here", "whats-new"),
    ("ch00-primer.md", "Ch 0", "Primer: Agentic AI From Zero", "Start Here", "ch00"),
    ("ch01-evolution.md", "Ch 1", "The Evolution of AI Systems", "Module A — Foundations", "ch01"),
    ("ch02-agent-anatomy.md", "Ch 2", "Anatomy of an AI Agent", "Module A — Foundations", "ch02"),
    ("ch03-design-patterns.md", "Ch 3", "Agent Design Patterns", "Module A — Foundations", "ch03"),
    ("ch04-agent-graphs.md", "Ch 4", "Agent Graphs & State Machines", "Module B — Orchestration & Harness", "ch04"),
    ("ch05-agent-harness.md", "Ch 5", "Agent Harness Engineering", "Module B — Orchestration & Harness", "ch05"),
    ("ch06-agent-backend.md", "Ch 6", "Backend & System Design for Agent Services", "Module B — Orchestration & Harness", "ch06"),
    ("ch07-deployment.md", "Ch 7", "Deploying Agent Systems", "Module B — Orchestration & Harness", "ch07"),
    ("ch08-context-engineering.md", "Ch 8", "Context Engineering", "Module B — Orchestration & Harness", "ch08"),
    ("ch09-memory-architecture.md", "Ch 9", "Memory Architecture", "Module B — Orchestration & Harness", "ch09"),
    ("ch10-enterprise-rag.md", "Ch 10", "Enterprise RAG, Properly", "Module C — Knowledge Architecture", "ch10"),
    ("ch11-knowledge-graphs.md", "Ch 11", "Knowledge Graphs & Graph RAG", "Module C — Knowledge Architecture", "ch11"),
    ("ch12-knowledge-routing.md", "Ch 12", "Agentic Retrieval & Knowledge Routing", "Module C — Knowledge Architecture", "ch12"),
    ("ch13-tools-function-calling.md", "Ch 13", "Tools & Function Calling", "Module D — Tools, MCP & Multi-Agent", "ch13"),
    ("ch14-mcp-protocol-stack.md", "Ch 14", "MCP, A2A & Protocol Stack", "Module D — Tools, MCP & Multi-Agent", "ch14"),
    ("ch15-multi-agent.md", "Ch 15", "Multi-Agent Systems", "Module D — Tools, MCP & Multi-Agent", "ch15"),
    ("ch16-observability.md", "Ch 16", "Agent Observability & Traceability", "Module E — Production AI", "ch16"),
    ("ch17-evals.md", "Ch 17", "Evals", "Module E — Production AI", "ch17"),
    ("ch18-reliability-cost.md", "Ch 18", "Reliability & Cost Engineering", "Module E — Production AI", "ch18"),
    ("ch19-security-guardrails.md", "Ch 19", "Security & Guardrails", "Module F — Governance & Platform", "ch19"),
    ("ch20-autonomy-governance.md", "Ch 20", "Autonomy Levels & Governance", "Module F — Governance & Platform", "ch20"),
    ("ch21-reference-architecture.md", "Ch 21", "Enterprise Reference Architecture", "Module F — Governance & Platform", "ch21"),
    ("ch22-interview-qa.md", "Ch 22", "Interview Q&A Bank", "Module F — Governance & Platform", "ch22"),
    ("ch23-case-study.md", "Ch 23", "End-to-End Case Studies", "Module F — Governance & Platform", "ch23"),
    ("ch24-model-strategy.md", "Ch 24", "Model Strategy & Multi-Model Architecture", "Module G — The Architect's Toolkit", "ch24"),
    ("ch25-failure-engineering.md", "Ch 25", "How Agentic Systems Fail", "Module G — The Architect's Toolkit", "ch25"),
    ("ch26-distributed-agent-systems.md", "Ch 26", "Distributed Agent Systems", "Module G — The Architect's Toolkit", "ch26"),
    ("ch27-decision-frameworks.md", "Ch 27", "Architecture Decision Frameworks", "Module G — The Architect's Toolkit", "ch27"),
    ("ch28-ecosystem-landscape.md", "Ch 28", "The Agentic AI Ecosystem & Radar", "Module G — The Architect's Toolkit", "ch28"),
    ("ch29-incident-response.md", "Ch 29", "Agent Incident Response", "Module H — Operate & Recover", "ch29"),
    ("ch30-rescue-playbook.md", "Ch 30", "Rescuing a Broken Agentic System", "Module H — Operate & Recover", "ch30"),
    ("ch31-coding-agents.md", "Ch 31", "Coding Agents in the Enterprise", "Module H — Operate & Recover", "ch31"),
    ("ch32-inference-engineering.md", "Ch 32", "Inference Engineering & GPU Architecture", "Module I — Advanced AI Engineering", "ch32"),
    ("ch33-advanced-evaluation.md", "Ch 33", "Advanced Evaluation & Reliability Engineering", "Module I — Advanced AI Engineering", "ch33"),
    ("ch34-voice-ai.md", "Ch 34", "Voice AI & Real-Time Agent Systems", "Module I — Advanced AI Engineering", "ch34"),
    ("ch35-multimodal-agents.md", "Ch 35", "Multimodal & Computer-Use Agents", "Module I — Advanced AI Engineering", "ch35"),
    ("ch36-agent-platform-control-plane.md", "Ch 36", "Enterprise Agent Platform & Control Plane", "Module J — Enterprise Agent Platform Engineering", "ch36"),
    ("ch37-agent-security-engineering.md", "Ch 37", "Agent Security Engineering: Threat Modelling", "Module J — Enterprise Agent Platform Engineering", "ch37"),
    ("ch38-ai-finops-capacity.md", "Ch 38", "AI FinOps, Capacity Planning & Optimization", "Module J — Enterprise Agent Platform Engineering", "ch38"),
    ("ch39-operating-model.md", "Ch 39", "Agent Lifecycle, Governance & Operating Model", "Module J — Enterprise Agent Platform Engineering", "ch39"),
    ("ch40-interview-framework.md", "Ch 40", "AI System Design Interview & Question Bank", "Module K — Architect Interview & Leadership Lab", "ch40"),
    ("ch41-architecture-case-studies.md", "Ch 41", "Enterprise Architecture Case Studies", "Module K — Architect Interview & Leadership Lab", "ch41"),
    ("ch42-decision-lab-adrs.md", "Ch 42", "Architecture Decision Lab & ADRs", "Module K — Architect Interview & Leadership Lab", "ch42"),
    ("ch43-strategy-roi-executive.md", "Ch 43", "AI Strategy, ROI & Executive Communication", "Module K — Architect Interview & Leadership Lab", "ch43"),
]

# Hash/order used before stable ids existed (index == position). Used once by
# the reader to migrate saved progress from index-keyed to id-keyed storage.
LEGACY_IDS = ["overview"] + ["ch%02d" % n for n in range(1, 29)]

# Audience reading paths. Each section card class maps to the paths it belongs
# to; "core" is any unclassified H2 (the chapter's main teaching sections).
TRACKS = [
    ("all", "Everything"),
    ("beginner", "Beginner"),
    ("engineer", "AI Engineer"),
    ("senior", "Senior AI Engineer"),
    ("principal", "Principal AI Engineer"),
    ("architect", "Architect"),
    ("manager", "Manager / Leader"),
]
ALL_TRACKS = "beginner engineer senior principal architect manager"
TRACK_MAP = {
    "path": ALL_TRACKS,
    "start": ALL_TRACKS,
    "lead": "manager principal architect",
    "why": ALL_TRACKS,
    "worked": "beginner engineer senior principal architect",
    "failure": ALL_TRACKS,
    "core": "beginner engineer senior principal architect",
    "design": "senior principal architect",
    "tradeoffs": "senior principal architect manager",
    "industry": "principal architect manager",
    "current": ALL_TRACKS,
    "radar": "principal architect manager",
    "lab": "engineer senior",
    "architect": "principal architect",
    "governance": "principal architect manager",
    "interview": "engineer senior principal architect",
    "qa": "engineer senior principal architect",
}

# Core teaching sections that leaders should also see on the Manager path
MANAGER_CORE = re.compile(r"interview formats|project deep-dive|architecture review simulations|capstone|beyond banking|agent sre|platform migration")

# (keyword-in-h2-text, css-class-suffix, icon, card-title-override-or-None)
SECTION_RULES = [
    (r"prerequisites, outcomes", "path", "🎯", "Prerequisites, outcomes and assessment"),
    (r"\bstart here\b", "start", "🟢", None),
    (r"\blead it\b|for managers and leaders", "lead", "🧭", None),
    (r"current examples", "current", "📅", None),
    (r"\bradar\b", "radar", "📡", None),
    (r"governance\s*&?\s*security lens", "governance", "🛡️", "Governance & Security Lens"),
    (r"interview questions\s*&?\s*answers", "qa", "🎤", "Interview Questions & Answers"),
    (r"interview-ready lines", "interview", "💬", "Interview-Ready Lines"),
    (r"architect'?s take", "architect", "🏦", None),
    (r"hands-on lab", "lab", "🧪", None),
    (r"why the industry needed", "why", "🎯", None),
    (r"worked example", "worked", "🧩", None),
    (r"a failure story|the fix, |a wrong recommendation|a duplicate refund|notification storm|fraud flag|identity trap", "failure", "🔥", None),
    (r"trade-?offs?", "tradeoffs", "🔄", None),
    (r"design decisions?", "design", "⚖️", None),
    (r"industry implementation|how companies actually implement", "industry", "🏭", None),
]

BIO_CARD = """<div class="bio-card" style="background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:20px 24px;margin-bottom:28px;box-shadow:0 2px 8px rgba(0,0,0,0.04);">
  <h2 style="margin-top:0;font-size:1.6em;margin-bottom:4px;">Hi there 👋 I'm Ajay Jangid</h2>
  <div style="color:var(--accent);font-weight:600;font-size:1.05em;margin-bottom:12px;">🚀 AI Architect | GenAI | Agentic AI | Enterprise AI Systems</div>
  <p style="margin:0 0 12px;font-size:0.96em;line-height:1.65;">
    An <strong>AI Architect</strong> with <strong>7+ years of experience</strong> across AI/ML, NLP, Search, and Information Retrieval, specializing in designing production-grade <strong>Generative AI, Agentic Workflows, and Multi-Agent Platforms</strong>.
  </p>
  <div style="font-size:0.9em;display:flex;gap:14px;flex-wrap:wrap;align-items:center;">
    <a href="https://www.linkedin.com/in/ajayjangid21/" target="_blank" style="color:var(--accent);font-weight:600;text-decoration:none;">🔗 LinkedIn</a>
    <span style="color:var(--muted)">•</span>
    <a href="https://medium.com/@jangidajay271" target="_blank" style="color:var(--accent);font-weight:600;text-decoration:none;">✍️ Medium</a>
    <span style="color:var(--muted)">•</span>
    <a href="mailto:jangidajay271@gmail.com" style="color:var(--accent);font-weight:600;text-decoration:none;">✉️ Contact</a>
  </div>
</div>"""


# ---------------------------------------------------------------- dashboard data
# Content for the overview dashboard (rendered client-side so it can show the
# reader's own progress). Edit here; the build injects it as `const DASH`.
MODULE_INFO = {
    "Start Here": ("Start", "Orientation, the changelog and a primer for newcomers."),
    "Module A — Foundations": ("Build agents", "What an agent is, how it works, and when not to use one."),
    "Module B — Orchestration & Harness": ("Build agents", "Graphs, harnesses, backends, deployment, context and memory."),
    "Module C — Knowledge Architecture": ("Knowledge and tools", "RAG, knowledge graphs, routing and the data platform underneath."),
    "Module D — Tools, MCP & Multi-Agent": ("Knowledge and tools", "Tool design, MCP and A2A, and when multi-agent is worth it."),
    "Module E — Production AI": ("Run in production", "Observability, evaluation, reliability, cost and agent SLOs."),
    "Module F — Governance & Platform": ("Run in production", "Security, autonomy and governance, and the reference architecture."),
    "Module G — The Architect's Toolkit": ("Run in production", "Model strategy, failure modes, distributed agents and decisions."),
    "Module H — Operate & Recover": ("Run in production", "Incident response, rescuing broken systems, coding agents."),
    "Module I — Advanced AI Engineering": ("Scale the platform", "Inference and GPUs, advanced evaluation, voice and multimodal."),
    "Module J — Enterprise Agent Platform Engineering": ("Scale the platform", "Control plane, threat modelling, FinOps and the operating model."),
    "Module K — Architect Interview & Leadership Lab": ("Prove it", "System design interviews, case studies, decisions and strategy."),
}
PATHS = [
    ("beginner", "Beginner", "New to agents. Start with the primer and the foundations.", ["ch00", "ch01", "ch02", "ch03"]),
    ("engineer", "AI Engineer", "Build RAG, agents and LLM features that work.", ["ch10", "ch24", "ch40"]),
    ("senior", "Senior AI Engineer", "Run agents in production: incidents, inference, reliability.", ["ch29", "ch32", "ch18", "ch40"]),
    ("principal", "Principal AI Engineer", "Platform, security and technical defence.", ["ch36", "ch37", "ch40"]),
    ("architect", "Architect", "Enterprise design end to end, then defend it.", ["ch21", "ch41", "ch42"]),
    ("manager", "Manager / Leader", "Operating model, risk, value and what to ask your teams.", ["ch39", "ch43"]),
]
PROJECTS = [
    ("Enterprise Banking Agent Platform", "Router and domain agents with graph orchestration, MCP tools, guardrails, evals and a deployed async backend.",
     "can take an agent from prototype to a governed production service.", ["ch04", "ch06", "ch07", "ch14", "ch21", "ch37"]),
    ("Enterprise Knowledge Intelligence Platform", "Routes questions across vector search, a knowledge graph and SQL, with permission-aware retrieval and citations.",
     "can design retrieval that is measurably correct and permission-safe.", ["ch10", "ch11", "ch12"]),
    ("Agent Evaluation & Observability Platform", "Traces, change ledger, pass^k eval gates, calibrated judges and correctness SLOs.",
     "can tell which agent failed, why and at what cost — and prove a change was safe.", ["ch16", "ch17", "ch18", "ch29", "ch33"]),
    ("Enterprise Agent Control Plane", "Registry, gateways, delegation, policy as code, budgets, deployed as two statically stable cells.",
     "understand the platform behind the agents, not just the agents.", ["ch36", "ch37", "ch38", "ch39"]),
    ("Real-Time Voice AI Platform", "Streaming Hindi-English ASR, routed LLM inference, streaming TTS, barge-in, GPU sizing and cost model.",
     "can size and run latency-critical AI infrastructure.", ["ch32", "ch34"]),
]
# Public links for each project's code or demo, once published. Empty = not yet.
GH_PROJECT = "https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent"
PROJECT_LINKS = {"Enterprise Banking Agent Platform": GH_PROJECT}
BUILD_PATH = [
    ("Design the workflow", "Only routing and wording are model decisions; every action ends in an explicit state.", ["ch04", "ch13"]),
    ("Ground it in bank policy", "Only current, permitted policy reaches the model, and the trace proves which version.", ["ch10", "ch12"]),
    ("Add tools, memory and approval", "Tools over MCP, preferences across sessions, approvals that revalidate, exactly one dispute.", ["ch09", "ch13", "ch14"]),
    ("Trace and break it", "The trace says who decided, which tool version ran, and what the provider confirmed.", ["ch16", "ch29"]),
    ("Evaluate and tune it", "A before-and-after report from the same app, and a judge checked against human labels.", ["ch17", "ch33", "ch32"]),
    ("Deploy and defend it", "A running service on AWS or Azure, a one-command rollback, and evidence for the review.", ["ch07", "ch40"]),
]


def find_chapter_file(pattern_name):
    p = os.path.join(CHAPTERS_DIR, pattern_name)
    if os.path.exists(p):
        return p
    matches = glob.glob(p)
    return matches[0] if matches else None


LIST_RE = re.compile(r"^(\s*)([-*+]|\d+\.)\s+")


def normalize_lists(md_text):
    """Python-Markdown is stricter than GitHub: a list must follow a blank
    line, and nested items need 4-space indents. Authors write GitHub-style,
    so fix both here (outside code fences) instead of in every chapter."""
    out, in_fence, prev = [], False, ""
    for line in md_text.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence:
            m = LIST_RE.match(line)
            if m:
                indent = len(m.group(1))
                if 0 < indent < 4:  # 2-space nesting -> 4-space nesting
                    line = "    " + line.lstrip()
                prev_is_list = bool(LIST_RE.match(prev)) or (prev.startswith(" ") and prev.strip())
                if prev.strip() and not prev_is_list and not prev.lstrip().startswith(("|", ">")):
                    out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def md_to_soup(md_text):
    md_text = normalize_lists(md_text)
    html_out = markdown.markdown(
        md_text,
        extensions=["fenced_code", "tables", "sane_lists", "md_in_html"],
    )
    return BeautifulSoup(html_out, "html.parser")


def transform_mermaid_and_diagrams(soup):
    for pre in soup.find_all("pre"):
        code = pre.find("code")
        if not code:
            continue
        classes = code.get("class", [])
        is_mermaid = any(c == "language-mermaid" for c in classes)
        is_text = any(c == "language-text" for c in classes)
        if is_mermaid:
            raw = code.decode_contents()
            raw = html.unescape(raw)
            card = soup.new_tag("div", **{"class": "visual-diagram-card"})
            badge = soup.new_tag("span", **{"class": "diagram-badge"})
            badge.string = "DIAGRAM"
            mm = soup.new_tag("div", **{"class": "mermaid"})
            mm.append(NavigableString(raw))
            card.append(badge)
            card.append(mm)
            pre.replace_with(card)
        elif is_text:
            raw = code.decode_contents()
            raw = html.unescape(raw)
            box = soup.new_tag("div", **{"class": "diagram-box"})
            newpre = soup.new_tag("pre")
            newpre.append(NavigableString(raw))
            box.append(newpre)
            pre.replace_with(box)
    return soup


def classify_h2(text):
    t = text.lower()
    for pattern, cls, icon, title_override in SECTION_RULES:
        if re.search(pattern, t):
            return cls, icon, title_override
    return None, None, None


def wrap_section_cards(soup, all_tracks=False):
    """Wrap every H2 (and its following siblings up to the next H2/H1/HR) in a
    block tagged with the audience reading paths it belongs to. Classified
    H2s become styled callout cards; unclassified ones are the chapter's core
    teaching sections and stay plain."""
    body_children = list(soup.contents)
    h2s = [el for el in body_children if getattr(el, "name", None) == "h2"]

    for h2 in h2s:
        cls, icon, title_override = classify_h2(h2.get_text())

        siblings = []
        node = h2.next_sibling
        while node is not None:
            nxt = node.next_sibling
            if getattr(node, "name", None) in ("h1", "h2", "hr"):
                break
            siblings.append(node)
            node = nxt

        tracks = ALL_TRACKS if all_tracks else TRACK_MAP.get(cls or "core", ALL_TRACKS)
        if not cls and not all_tracks and MANAGER_CORE.search(h2.get_text().lower()):
            tracks = ALL_TRACKS
        title_text = title_override if title_override else h2.get_text()
        if cls:  # the card header shows its own icon; drop a duplicate emoji from the heading
            title_text = re.sub(r"^[^\w(]+", "", title_text).strip()

        if not cls:
            wrapper = soup.new_tag("div", **{"class": "track-block",
                                             "data-tracks": tracks,
                                             "data-title": title_text})
            h2.insert_before(wrapper)
            wrapper.append(h2.extract())
            for sib in siblings:
                wrapper.append(sib.extract())
            continue

        wrapper = soup.new_tag("div", **{"class": f"track-block section-card section-{cls}",
                                         "data-tracks": tracks,
                                         "data-title": title_text})
        h2.insert_before(wrapper)
        h2.extract()

        header = soup.new_tag("div", **{"class": "section-card-header"})
        icon_span = soup.new_tag("span", **{"class": "section-card-icon"})
        icon_span.string = icon
        title_span = soup.new_tag("span", **{"class": "section-card-title"})
        title_span.string = title_text
        header.append(icon_span)
        header.append(title_span)
        wrapper.append(header)

        body = soup.new_tag("div", **{"class": "section-card-body"})
        for sib in siblings:
            body.append(sib.extract())
        wrapper.append(body)

        if cls == "interview":
            ul = body.find("ul")
            if ul:
                ul["class"] = ul.get("class", []) + ["interview-list"]

    return soup


_svg_counter = [0]


def embed_svg_diagrams(soup):
    """Replace <img src=".../assets/diagrams/X.svg"> with the inline SVG so the
    reader stays a single self-contained file (works offline) and the diagram
    picks up the reader's light/dark theme variables. IDs are namespaced per
    embed so markers in different diagrams never collide."""
    for img in soup.find_all("img"):
        src = img.get("src", "")
        if "assets/diagrams/" not in src or not src.endswith(".svg"):
            continue
        path = os.path.join(REPO_ROOT, "assets", "diagrams", os.path.basename(src))
        if not os.path.exists(path):
            raise SystemExit(f"Missing diagram: {path}")
        with open(path, "r", encoding="utf-8") as f:
            svg = f.read()
        svg = re.sub(r"<\?xml[^>]*>\s*", "", svg)
        _svg_counter[0] += 1
        ns = f"d{_svg_counter[0]}-"
        svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{ns}{m.group(1)}"', svg)
        svg = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{ns}{m.group(1)})", svg)
        alt = img.get("alt", "")
        fig = BeautifulSoup(
            '<figure class="svg-figure"><span class="diagram-badge">VISUAL</span>'
            + svg + "<figcaption></figcaption></figure>", "html.parser")
        fig.figcaption.string = alt
        target = img.parent if img.parent.name == "p" and len(img.parent.contents) == 1 else img
        target.replace_with(fig)
    return soup


FRESH_PREFIXES = ("last verified", "last reviewed")


def style_freshness(soup):
    """A quote paragraph starting with 'Last verified' / 'Last reviewed' becomes
    the freshness badge. Markdown merges consecutive '>' blocks into one
    blockquote, so the stamp is split out of the opening quote if needed."""
    for bq in list(soup.find_all("blockquote")):
        paras = bq.find_all("p", recursive=False)
        for para in paras:
            if para.get_text().strip().lower().startswith(FRESH_PREFIXES):
                if len(paras) == 1:
                    bq["class"] = bq.get("class", []) + ["freshness"]
                else:
                    new_bq = soup.new_tag("blockquote", **{"class": "freshness"})
                    new_bq.append(para.extract())
                    bq.insert_after(new_bq)
                break
    return soup


# Orientation pages: every section is for every reader.
# Chapters written for every reader, managers included
ALL_TRACK_PAGES = {"overview", "whats-new", "ch00", "ch39", "ch43"}


LABEL_EMOJI = re.compile("^[\\s\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u23E9-\u23FA\uFE0F]+")


def strip_label_emoji(soup):
    """Presentation only: drop a leading emoji from headings and bold labels,
    so the reader keeps one quiet visual language. The markdown is unchanged."""
    for el in soup.find_all(["h1", "h2", "h3", "h4", "strong", "summary", "span"]):
        first = next((n for n in el.descendants if isinstance(n, NavigableString) and n.strip()), None)
        if first is not None and LABEL_EMOJI.match(first):
            first.replace_with(LABEL_EMOJI.sub("", first, count=1))
    return soup


def chapter_to_html(md_path, extra_prefix_html=None, all_tracks=False):
    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()
    soup = md_to_soup(text)
    soup = transform_mermaid_and_diagrams(soup)
    soup = embed_svg_diagrams(soup)
    soup = style_freshness(soup)
    soup = wrap_section_cards(soup, all_tracks=all_tracks)
    soup = strip_label_emoji(soup)
    body_html = "".join(str(c) for c in soup.contents)
    if extra_prefix_html:
        body_html = extra_prefix_html + body_html
    return body_html


def dash_data():
    """Counts and content for the overview dashboard, derived from the chapters."""
    modules, seen = [], set()
    for _f, _l, _t, m, _i in CHAPTER_ORDER:
        if m not in seen:
            seen.add(m)
            stage, blurb = MODULE_INFO.get(m, ("", ""))
            letter, _, name = m.partition(" — ")
            modules.append({"key": m, "letter": letter.replace("Module ", "") if name else "", "name": name or m,
                            "stage": stage, "blurb": blurb})
    ch40 = open(os.path.join(CHAPTERS_DIR, "ch40-interview-framework.md"), encoding="utf-8").read()
    n_q = len(re.findall(r"^\*\*(?:L\d\.\d+|[A-Z]\d{1,2}) \[(?:Senior|Architect|Principal)\]", ch40, re.M))
    ch41 = open(os.path.join(CHAPTERS_DIR, "ch41-architecture-case-studies.md"), encoding="utf-8").read()
    n_cases = len(re.findall(r"^## Case \d", ch41, re.M))
    ch42 = open(os.path.join(CHAPTERS_DIR, "ch42-decision-lab-adrs.md"), encoding="utf-8").read()
    n_dec = len(re.findall(r"^## (?:Challenge|Decision) \d", ch42, re.M))
    return {
        "modules": modules,
        "paths": [{"id": i, "label": l, "blurb": b, "chapters": c} for i, l, b, c in PATHS],
        "build": {"url": GH_PROJECT, "setup": GH_PROJECT.replace("/tree/", "/blob/") + "/SETUP.md",
                  "milestones": [{"title": t, "result": r, "chapters": c} for t, r, c in BUILD_PATH]},
        "projects": [{"name": n, "what": w, "proves": p, "chapters": c, "link": PROJECT_LINKS.get(n, "")}
                     for n, w, p, c in PROJECTS],
        "interview": {"questions": n_q, "cases": n_cases, "decisions": n_dec},
        "chapters": sum(1 for c in CHAPTER_ORDER if c[1].startswith("Ch ")),
    }


def course_data():
    """Publish a lightweight topic index. Only the standalone reader embeds all bodies."""
    with open(f"{SCRIPT_DIR}/courses.json", encoding="utf-8") as f:
        courses = json.load(f)
    reserved = {item[-1] for item in CHAPTER_ORDER} | {
        "home", "courses", "interview", "projects", "design", "labs", "challenges",
        "resources", "diagrams", "plan", "technical", "board", "readiness", "calculators", "failures", "tracker"}
    offline = {}
    for course in courses:
        key = course["id"]
        if not re.fullmatch(r"[a-z][a-z0-9-]*", key) or key in reserved:
            raise ValueError(f"Invalid or duplicate course route {key}")
        reserved.add(key)
        if course.get("reader") == "enterprise":
            continue
        with open(f"{SCRIPT_DIR}/content/{key}.json", encoding="utf-8") as f:
            lessons = json.load(f)
        ids = {lesson["id"] for lesson in lessons}
        if not ids or len(ids) != len(lessons):
            raise ValueError(f"Missing or duplicate lessons in {key}")
        for chapter, links in course.get("connections", {}).items():
            if chapter not in {item[-1] for item in CHAPTER_ORDER} or not set(links) <= ids:
                raise ValueError(f"Invalid connection {key} / {chapter}")
        offline[key] = lessons
        course["lessons"] = []
        for lesson in lessons:
            topics = lesson["topics"]
            if not topics or len(set(t["id"] for t in topics)) != len(topics):
                raise ValueError(f"Missing or duplicate topics in {key} / {lesson['id']}")
            summary = [{k: v for k, v in t.items() if k != "body"} for t in topics]
            course["lessons"].append({**lesson, "topics": summary})
    def as_js(data):
        return json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    return as_js(courses), as_js(offline)


def build(catalog_only=False):
    cached = {}
    if catalog_only:
        with open(f"{REPO_ROOT}/index.html", encoding="utf-8") as f:
            old = f.read()
        previous = json.loads(re.search(r"const META = (\[.*?\]);", old, re.S)[1])
        sections = re.findall(r'<section class="chapter" id="c(\d+)" hidden>\n(.*?)\n</section>(?=\n\n<section class="chapter"|\n  </main>)', old, re.S)
        if [m["id"] for m in previous] != [row[-1] for row in CHAPTER_ORDER] or [int(i) for i,_ in sections] != list(range(len(previous))):
            raise SystemExit("Chapter list changed. Run a full build.")
        cached = {int(i): body for i, body in sections}
    elif markdown is None:
        raise SystemExit("Install markdown and beautifulsoup4 for a full build.")
    # Render the SVG diagrams from their specs first, so the reader always
    # embeds the current version (reader/diagram_specs.py is the source).
    import sys
    sys.path.insert(0, SCRIPT_DIR)
    if not catalog_only:
        import diagrams
        print("Rendered", diagrams.build_all(), "diagrams")
    with open(f"{SCRIPT_DIR}/reader-base.css", "r", encoding="utf-8") as f:
        orig_css = f.read()
    orig_css_body = orig_css.split("\n", 1)[1]  # drop leading "<style>" line
    orig_css_body = re.sub(r"</style>\s*$", "", orig_css_body.rstrip())  # drop trailing "</style>" line

    with open(f"{SCRIPT_DIR}/reader-shell.js", "r", encoding="utf-8") as f:
        orig_script = f.read()  # full "<script>...</script>"

    # Fix the read-time / word-count calc to ignore diagram content, and skip
    # wrapping diagram/mermaid blocks in a code-copy container.
    orig_script = orig_script.replace(
        "if (pre.classList.contains('mermaid')) return;",
        "if (pre.classList.contains('mermaid')) return;\n    if (pre.closest('.diagram-box') || pre.closest('.visual-diagram-card')) return;",
    )
    orig_script = orig_script.replace(
        "const text = currentSec.innerText || '';\n  const wordCount = text.split(/\\s+/).length;",
        "const clone = currentSec.cloneNode(true);\n  clone.querySelectorAll('.visual-diagram-card, .diagram-box').forEach(n => n.remove());\n  const text = clone.innerText || '';\n  const wordCount = text.split(/\\s+/).filter(Boolean).length;",
    )

    extra_css = """
/* ============ v2 additions: section callout cards ============ */
.section-card {
  border: 1px solid var(--border);
  border-left: 4px solid var(--accent);
  background: var(--card-bg);
  border-radius: 10px;
  padding: 4px 20px 18px;
  margin: 26px 0;
}
.section-card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 0 10px;
  font-family: 'Outfit', sans-serif;
}
.section-card-icon { font-size: 1.3rem; line-height: 1; }
.section-card-title {
  font-weight: 700;
  font-size: 1.05rem;
  color: var(--ink);
}
.section-card-body > *:first-child { margin-top: 0; }
.section-card-body > *:last-child { margin-bottom: 0; }

.section-why       { border-left-color: #f59e0b; }
.section-worked     { border-left-color: #6366f1; }
.section-failure    { border-left-color: #ef4444; }
.section-design     { border-left-color: #3b82f6; }
.section-tradeoffs  { border-left-color: #a855f7; }
.section-industry   { border-left-color: #14b8a6; }
.section-lab        { border-left-color: #22c55e; }
.section-architect  { border-left-color: #d97706; }
.section-governance {
  border-left-color: #dc2626;
  background: linear-gradient(135deg, var(--card-bg), rgba(220,38,38,0.05));
}
.section-interview  {
  border-left-color: #64748b;
  background: transparent;
}
.section-qa {
  border-left-color: #0891b2;
  background: transparent;
}
.section-qa .section-card-body p:has(> strong:only-child) {
  color: #0891b2;
  margin-bottom: 6px;
}

/* Interview-ready lines as quote chips */
ul.interview-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
ul.interview-list li {
  position: relative;
  padding: 10px 16px 10px 38px;
  background: var(--panel);
  border: 1px solid var(--panel-border);
  border-radius: 8px;
  font-style: italic;
  color: var(--ink);
  font-size: 0.95rem;
}
ul.interview-list li::before {
  content: "\\201C";
  position: absolute;
  left: 12px;
  top: 4px;
  font-size: 1.6rem;
  font-style: normal;
  color: var(--accent);
  opacity: 0.7;
  font-family: Georgia, serif;
}

/* Plain ASCII diagram boxes (non-mermaid) */
.diagram-box {
  background: var(--pre-bg);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 18px 20px;
  margin: 22px 0;
  overflow-x: auto;
}
.diagram-box pre {
  margin: 0;
  background: transparent;
  color: var(--pre-ink);
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.82rem;
  line-height: 1.5;
}

/* Mermaid diagram cards */
.visual-diagram-card { overflow-x: auto; }
.visual-diagram-card svg { max-width: 100%; height: auto; }

/* De-duplicated single meta bar spacing */
.chapter-meta-bar { margin-bottom: 20px; flex-wrap: wrap; gap: 10px; }

/* ============ v3: audience layers, visuals, freshness ============ */
.section-start { border-left-color: #22c55e; background: linear-gradient(135deg, var(--card-bg), rgba(34,197,94,0.06)); }
.section-lead  { border-left-color: #0ea5e9; background: linear-gradient(135deg, var(--card-bg), rgba(14,165,233,0.06)); }
.section-current { border-left-color: #eab308; }
.section-path { border-left-color: #f472b6; }

/* Reveal-on-click model answers (decision lab, interview bank, case studies) */
details { border: 1px solid var(--border); border-radius: 8px; background: var(--panel); margin: 10px 0 18px; padding: 0 14px; }
details > summary { cursor: pointer; padding: 10px 0; font-weight: 600; color: var(--accent); list-style: none; }
details > summary::-webkit-details-marker { display: none; }
details > summary::before { content: "▸ "; }
details[open] > summary::before { content: "▾ "; }
details[open] { padding-bottom: 6px; }

/* Lab / interview progress */
.progress-sub { font-size: 0.78rem; color: var(--muted); margin-top: 8px; }
.meta-toggles { display: inline-flex; gap: 6px; align-items: center; flex-wrap: wrap; }
.meta-toggle { background: transparent; border: 1px solid var(--panel-border); color: var(--muted); border-radius: 6px; padding: 5px 9px; font-size: 0.8rem; cursor: pointer; }
.meta-toggle.on { border-color: var(--success); color: var(--success); }
.section-radar { border-left-color: #8b5cf6; }

.track-picker { display: inline-flex; align-items: center; gap: 6px; font-size: 0.85rem; color: var(--muted); }
.track-picker select {
  background: var(--panel); color: var(--ink); border: 1px solid var(--panel-border);
  border-radius: 6px; padding: 4px 8px; font: inherit; font-size: 0.85rem; max-width: 170px;
}
.track-banner {
  font-size: 0.88rem; color: var(--muted); background: var(--accent-light);
  border: 1px solid var(--border); border-radius: 8px; padding: 8px 14px; margin: -8px 0 18px;
}
.track-banner strong { color: var(--ink); }
.track-peek {
  display: none; width: 100%; text-align: left; cursor: pointer;
  background: transparent; border: 1px dashed var(--panel-border); border-radius: 8px;
  color: var(--muted); font: inherit; font-size: 0.86rem; padding: 8px 12px; margin: 10px 0;
}
.track-peek:hover { color: var(--ink); border-color: var(--accent); }
.track-block.track-collapsed { border: none; background: none; padding: 0; margin: 0; }
.track-block.track-collapsed > *:not(.track-peek) { display: none; }
.track-block.track-collapsed > .track-peek { display: block; }

.svg-figure {
  position: relative; margin: 26px 0; padding: 28px 16px 12px;
  background: var(--card-bg); border: 1px solid var(--border); border-radius: 12px;
  overflow-x: auto;
}
.svg-figure svg { display: block; width: 100%; height: auto; min-width: 520px; }
.svg-figure figcaption { font-size: 0.84rem; color: var(--muted); text-align: center; margin-top: 10px; }
.svg-figure .diagram-badge { position: absolute; top: 10px; left: 14px; }

blockquote.freshness {
  border-left: 3px solid var(--warning); background: var(--accent-light);
  font-size: 0.86rem; color: var(--muted); padding: 8px 14px; margin: 8px 0 22px; border-radius: 0 8px 8px 0;
}
blockquote.freshness p { margin: 0; }

@media (max-width: 520px) {
  .track-picker-label { display: none; }
  .track-picker select { max-width: 130px; }
}
"""

    with open(f"{SCRIPT_DIR}/reader-theme.css", "r", encoding="utf-8") as f:
        theme_css = f.read()
    with open(f"{SCRIPT_DIR}/portal.css", encoding="utf-8") as f:
        theme_css += "\n" + f.read()
    import academy
    academy.build()
    course_index, offline_data = course_data()
    with open(f"{SCRIPT_DIR}/practice.css", encoding="utf-8") as f:
        theme_css += "\n" + f.read()
    with open(f"{SCRIPT_DIR}/courses.css", encoding="utf-8") as f:
        theme_css += "\n" + f.read()
    with open(f"{SCRIPT_DIR}/visuals.css", encoding="utf-8") as f:
        theme_css += "\n" + f.read()
    with open(f"{SCRIPT_DIR}/visuals.js", encoding="utf-8") as f:
        orig_script = orig_script.replace("// Shared diagram renderer", f.read())
    with open(f"{SCRIPT_DIR}/portal.js", encoding="utf-8") as f:
        portal_js = f.read()
    with open(f"{SCRIPT_DIR}/courses.js", encoding="utf-8") as f:
        scripts = f"const COURSES = {course_index};\nconst embeddedCourses = {{}};\n" + portal_js + "\n" + f.read()
    with open(f"{SCRIPT_DIR}/practice.js", encoding="utf-8") as f:
        scripts += "\n" + f.read()
    orig_script = orig_script.replace("// Portal entry", scripts)
    full_css = "<style>\n" + orig_css_body.rstrip() + "\n" + extra_css + "\n" + theme_css + "\n</style>"

    # Build META for JS + sections HTML
    meta_entries = []
    sections_html_parts = []

    for i, (fname, label, title, module, cid) in enumerate(CHAPTER_ORDER):
        path = find_chapter_file(fname)
        if not path:
            raise SystemExit(f"Missing chapter file: {fname}")
        body_html = cached[i] if catalog_only else chapter_to_html(path, all_tracks=cid in ALL_TRACK_PAGES)
        if i == 0 and not catalog_only:
            body_html = ('<div id="dashboard" class="dashboard"></div>\n'
                         '<details class="full-curriculum"><summary>Full curriculum description, module by module</summary>\n'
                         + body_html + '\n</details>')
        sections_html_parts.append(
            f'<section class="chapter" id="c{i}" hidden>\n{body_html}\n</section>'
        )
        meta_entries.append(
            '  {"id": %s, "label": %s, "title": %s, "module": %s}'
            % (
                json.dumps(cid, ensure_ascii=False),
                json.dumps(label, ensure_ascii=False),
                json.dumps(title, ensure_ascii=False),
                json.dumps(module, ensure_ascii=False),
            )
        )

    sections_html = "\n\n".join(sections_html_parts)
    meta_js = (
        "const META = [\n" + ",\n".join(meta_entries) + "\n];\n"
        + "const LEGACY_IDS = " + json.dumps(LEGACY_IDS) + ";\n"
        + "const TRACKS = " + json.dumps([{"id": t, "label": l} for t, l in TRACKS], ensure_ascii=False) + ";\n"
        + "const DASH = " + json.dumps(dash_data(), ensure_ascii=False) + ";\n\n"
    )

    # splice META into the script (replace the old META block)
    # NOTE: repl is a function (not the raw string) so backslash sequences
    # inside meta_js (e.g. a literal "\n" that could appear in JSON-escaped
    # text) are never interpreted as regex backreferences by re.sub.
    orig_script = re.sub(
        r"const META = \[.*?\];\n\n",
        lambda _m: meta_js,
        orig_script,
        count=1,
        flags=re.DOTALL,
    )

    n_chapters = sum(1 for c in CHAPTER_ORDER if c[1].startswith("Ch "))
    doc = f"""<!DOCTYPE html>
<html lang="en" class="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Enterprise AI Architect — GenAI, Agentic Systems & AI Platforms</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Serif:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<script defer src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
{full_css}
</head>
<body>

<div id="reading-progress"></div>

<header>
  <button class="mobile-toggle" id="sidebarToggle" aria-label="Toggle Sidebar">☰</button>
  <a href="#home" class="brand" aria-label="Enterprise AI Architect — course home">
    <svg class="brand-mark" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3.5" width="18" height="4" rx="1"/><rect x="3" y="10" width="18" height="4" rx="1"/><rect x="3" y="16.5" width="11" height="4" rx="1"/></svg>
    <span class="brand-text">Enterprise AI Architect</span>
  </a>

  <button id="menuToggle" aria-controls="siteNav" aria-expanded="false">Menu</button>
  <nav id="siteNav" aria-label="Main">
    <a href="#courses">Courses</a>
    <a href="#projects">Projects</a>
    <a href="#interview">Interview prep</a>
    <a href="#resources">Resources</a>
    <a href="https://github.com/Mrjaggu/agentic-ai-architect-learning" target="_blank" rel="noopener">GitHub ↗</a>
  </nav>
  <button class="search-btn" id="openSearch" aria-label="Search the course">
    <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
    <span>Search the course</span>
    <kbd>/</kbd>
  </button>

  <div class="header-right">
    <button class="theme-toggle" id="themeToggle" title="Switch between dark and light">Light</button>
  </div>
</header>

<main id="portal" hidden></main>
<div class="app-container">
  <aside class="sidebar" id="sidebar">
    <div class="progress-card">
      <div class="progress-card-title">
        <span>Curriculum Progress</span>
        <span id="progressPercent">0%</span>
      </div>
      <div class="progress-meter">
        <div class="progress-meter-fill" id="progressMeterFill"></div>
      </div>
      <div class="progress-sub" id="progressSub">Labs 0%, interview-ready 0%</div>
    </div>
    <div id="sidebarNav"></div>
    <div id="courseNav"></div>
  </aside>

  <main class="content-area">
    <div id="coursePage"></div>
    <div class="chapter-meta-bar" id="chapterMetaBar">
      <span id="readTime">~5 min read</span>
      <label class="track-picker" for="trackSelect"><span class="track-picker-label">Reading path</span>
        <select id="trackSelect" aria-label="Reading path"></select>
      </label>
      <span class="meta-toggles">
        <button id="toggleLabBtn" class="meta-toggle" title="Mark this chapter's lab or deliverable as done">Lab done</button>
        <button id="toggleInterviewBtn" class="meta-toggle" title="Mark yourself interview-ready on this chapter">Interview-ready</button>
        <button id="toggleCompleteBtn">Mark complete</button>
      </span>
    </div>
    <div class="track-banner" id="trackBanner" hidden></div>
{sections_html}
  </main>
  <nav class="page-toc" id="pageToc" aria-label="On this page"></nav>
</div>

<div class="bottom-nav">
  <button id="prevBtn">← <span class="nav-btn-label">Previous</span></button>
  <span id="posIndicator" style="font-size:0.88rem;color:var(--muted);font-weight:500;">Overview</span>
  <button id="nextBtn"><span class="nav-btn-label">Next</span> →</button>
</div>

<div class="modal-overlay" id="searchModal">
  <div class="search-modal">
    <div class="search-modal-header">
      <input type="text" id="searchInput" placeholder="Search chapters, topics, tools (e.g. MCP, LangGraph)" aria-label="Search the course" autofocus />
    </div>
    <div class="search-results" id="searchResults">
      <div style="padding:20px;text-align:center;color:var(--muted);font-size:0.9rem;">Type to search all {n_chapters} chapters and the interview bank...</div>
    </div>
  </div>
</div>

{orig_script}
</body>
</html>
"""

    with open(f"{REPO_ROOT}/index.html", "w", encoding="utf-8") as f:
        f.write(doc)
    with open(f"{REPO_ROOT}/Agentic-AI-Reader.html", "w", encoding="utf-8") as f:
        f.write(doc.replace("const embeddedCourses = {};", "const embeddedCourses = " + offline_data + ";", 1))

    print("Built", len(doc), "bytes;", len(CHAPTER_ORDER), "sections")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog-only", action="store_true", help="Reuse existing Agentic chapter HTML when only the catalog or shared reader changed")
    build(parser.parse_args().catalog_only)
