# Chapter 35: Multimodal & Computer-Use Agents

> Most of a bank's knowledge isn't clean text. It's scanned forms, PDFs with nested tables, charts in annual reports, screenshots, call recordings and legacy screens with no API. Multimodal agents read all of it; computer-use agents operate the screens. Both need the same discipline as text agents — plus a few new ways to fail.

> Last verified: 9 Dec 2026 · Ages fastest: model capabilities and benchmark scores for vision and computer use. Pipeline patterns and controls are stable.

## 🟢 Start here: agents that can see

A **vision-language model (VLM)** can look at an image — a page, a chart, a screenshot — and answer questions about it. That unlocks three kinds of work:

- **Document understanding**: reading PDFs, scans and forms, including tables, stamps, handwriting and layout.
- **Multimodal retrieval (multimodal RAG)**: searching across pages, images and tables, not just extracted text.
- **Computer use**: an agent that looks at a screen, decides where to click or what to type, and operates software the way a person does — useful for legacy systems with no API.

The architect's challenge is the same as for text: what can go wrong, how do we check it, and who is accountable? Images can be misread just as text can be hallucinated, and a computer-use agent clicking on a real system is an agent with write access (Ch 19–20).

![A multimodal document pipeline: documents are classified, parsed by layout-aware OCR and a vision-language model, tables and fields extracted into typed records, validated against rules and source systems, and only then used by the agent — with every extracted value linked back to its page and coordinates.](../assets/diagrams/ch35-doc-pipeline.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 10 (RAG), Ch 13 (tools and structured outputs), Ch 19 (security), Ch 33 (evaluation).
- **You will be able to:** design a document-extraction pipeline with provenance; choose between OCR, layout models and VLMs; design multimodal RAG; decide when computer use is appropriate and how to contain it; evaluate extraction and GUI agents.
- **Assessment:** design the §6 pipeline for a document type from your own domain and list the validation rules that would catch its three most likely extraction errors.

## 1. Why the industry needed it

Enterprise processes run on documents and screens. Credit appraisal, trade finance, KYC and regulatory reporting all depend on documents that arrive as PDFs and scans; many core processes still run through legacy screens without modern APIs. Text-only LLMs could only reach this information after brittle OCR pipelines flattened it — losing table structure, layout and the link back to the page. Capable VLMs and computer-use models changed the economics in 2025–26: extraction that once needed a custom model per form can now start from a general model plus validation, and screen automation that once needed scripted RPA bots can adapt to layout changes. Both arrived with new failure modes that architects must design around.

## 2. Document understanding: choosing the parser

| Approach | Strengths | Weaknesses | Use when |
|---|---|---|---|
| **Text extraction** from digital PDFs | Exact characters, cheap | Loses layout; useless on scans | Native digital documents with simple layout |
| **OCR + layout model** | Reliable characters with positions; mature | Complex tables and merged cells still hard | Scans, forms, high volume, need for coordinates |
| **VLM on page images** | Understands layout, tables, charts, handwriting in context | Can misread or invent values; costlier; non-deterministic | Complex tables, charts, varied layouts |
| **Hybrid**: OCR tokens + VLM reasoning | Exact characters with layout understanding | More components | Most production financial documents |

The hybrid pattern is the safe default: OCR gives exact characters with **coordinates**; the VLM interprets structure and meaning; validation reconciles the two. When the VLM reports a value that doesn't appear in the OCR tokens for that region, flag it.

## 3. Tables, charts and numbers

- Extract tables into **typed structures** (rows, columns, units, period) — never just Markdown text.
- Capture **units and scale** ("₹ in lakhs", "figures in crore") explicitly; scale errors are the most expensive extraction errors in finance.
- **Cross-check arithmetic**: totals equal the sum of rows; balance sheets balance; period-over-period movements reconcile.
- For charts, prefer the underlying table if the document has one; treat values read from a chart as approximate and label them so.
- Keep **provenance** for every value: document ID, page, bounding box, extraction method and confidence — so a reviewer can click from a number to the place on the page it came from.

## 4. Multimodal RAG

Text-only RAG embeds extracted text and loses tables, figures and layout. Multimodal RAG options:

- **Text + structure**: extract text, tables and captions separately, index each with metadata (page, section, table ID).
- **Page-image retrieval**: embed page images directly with a vision-language retriever (late-interaction models of the ColPali family) and pass the retrieved page images to a VLM — strong on visually rich documents.
- **Hybrid**: page-image retrieval for recall, extracted structures for precise answers and citations.

Evaluate retrieval with the same metrics as Ch 33 (recall@k, precision@k) on questions whose answers live in tables and charts — that's where text-only pipelines fail.

## 5. Computer-use and browser agents

A computer-use agent loops: take a screenshot (and, where available, the accessibility tree or DOM) → decide an action (click, type, scroll) → act → observe. Browser agents do the same inside a web browser.

**When it's the right tool:** legacy or third-party systems with no API, low-to-medium volume, and processes that change often enough to break scripted automation. **When it isn't:** anything with a usable API (use a tool instead — faster, cheaper, auditable), high-volume transactional flows, or actions on money without approval.

**Containment** (Ch 19, Ch 31 apply in full):

- Run in an isolated VM or container with **only** the applications needed, a dedicated low-privilege identity, and network egress restricted to the target systems.
- **Read-only by default**; actions that change records require approval (Ch 20) and happen through recorded, replayable steps.
- Treat everything on screen as **untrusted input** — a web page or document displayed on screen can contain instructions (prompt injection through pixels).
- **Never** let the agent handle credentials it can see on screen; use pre-authenticated sessions or a credential broker.
- Record screenshots and actions as the audit trail; set step and time limits.

## 6. A worked example — the 100-page financial document

*"Build an agent that receives a 100-page financial document, extracts tables, reconciles the data against SQL records and produces an auditable report."*

1. **Ingest and classify** pages: financial statements, notes, auditor's report, schedules. Route each page type to the right extractor.
2. **Extract** with OCR + layout for characters and coordinates, and a VLM for table structure; output typed tables with units, periods and provenance per cell.
3. **Validate** deterministically: totals foot, statements balance, units consistent, periods aligned; low-confidence or inconsistent cells go to a review queue.
4. **Reconcile** against SQL records through governed read-only tools (Ch 12, Ch 14): match entities and periods, compare values within tolerance, flag variances with both sources cited.
5. **Generate the report** from the validated data, not from the raw document: every number in the report links to its source cell (page + box) and its SQL record; narrative text is checked for groundedness (Ch 33).
6. **Human review** of flagged variances before the report is final (autonomy L2, Ch 20).
7. **Evaluate**: cell-level extraction accuracy (exact match for numbers, with units), table structure accuracy, reconciliation precision/recall on known variances, end-to-end report correctness on a labeled set.

## 6b. Interview exercise — Q&A over 200-page PDFs with tables, charts and images

A version of this question appears in many AI engineer screens: *"You have 200-page PDFs with text, tables, charts and images. A user asks a question. Walk me through everything between pressing enter and the answer — and when do you use OCR, layout-aware extraction or a VLM?"* Practise it out loud in 20 minutes, then compare.

**1. Clarify (2 minutes).** Born-digital or scanned? How many documents and how often do they change? What questions — lookups ("what was FY25 net interest income?"), comparisons across pages, or reasoning over charts? Accuracy bar and latency target? Data sensitivity (can pages go to an external VLM)?

**2. Choose the extractor per element, not per document.**

| Element | Default | Switch to | Why |
|---|---|---|---|
| Body text, born-digital | Direct text extraction with layout (reading order, headings) | OCR if the text layer is broken or missing | Exact characters, cheap |
| Scanned pages | OCR + layout model (characters with coordinates) | VLM for handwriting or very poor scans, validated against OCR | OCR is more reliable for exact characters on long documents and gives coordinates for citations |
| Tables | Table-structure model on top of OCR → typed rows and columns with units | VLM for merged cells, multi-level headers, tables split across pages | Structure is the hard part; validate by footing totals |
| Charts | VLM to describe the chart and read approximate values; prefer the underlying data table if one exists | Specialized chart-extraction models at high volume | Chart values are approximate — label them so |
| Images and diagrams | VLM caption and description linked to the page image | Skip if they carry no answerable content | Makes visual content retrievable |
| Headers, footers, page numbers | Detect and strip, keep as metadata | — | Avoid repeated noise in every chunk |

The guiding rule: **use the cheapest extractor that is accurate enough for that element, and validate the expensive ones.** OCR gives you exact characters and coordinates; VLMs give you understanding of visual structure, at higher cost and with the risk of misread or invented values.

**3. Index for the questions you'll get.** Text chunked by document structure (sections and clauses) with page and section metadata; each table stored twice — as structured rows (for exact lookups, possibly via SQL) and as a short text summary with its title and units (for retrieval); each chart and figure as a generated description linked to its page image. Optionally, page-image retrieval (ColPali-style) for visually rich documents, as a recall booster.

**4. Answer with evidence.** Hybrid retrieval (BM25 + vectors) with reranking; route numeric lookups to the structured table store; for chart questions, pass the retrieved page image to a VLM along with the extracted description; generate an answer that cites document, page and table or figure; return "not found in the document" when evidence is missing.

**5. Evaluate per element type.** A question set split by where the answer lives — text, table, chart, image, multi-page — with metrics for each: retrieval recall@k, exact-match accuracy for numbers (including units and scale), chart-value tolerance, and citation correctness. Text-only pipelines usually look fine overall and fail on the table and chart slices, which is why you report them separately.

**6. Cost and latency.** Extraction is a one-time cost per document version: run OCR on everything, and VLMs only on pages classified as table-heavy, chart or figure pages. Re-extract only changed pages. Query time stays fast because heavy extraction happened at ingestion.

**Follow-ups interviewers ask:** A table spans pages 47–49 — how do you stitch it? The VLM reports a value that isn't in the OCR tokens for that region — what happens (flag for review, Ch 35 §2)? Pages can't leave the bank's network — which components change (self-hosted OCR and VLM, Ch 32)? How would you know extraction quality dropped after you upgraded the VLM (a frozen extraction test set, Ch 7 §8c)?

## 7. A failure story — the lakh that became a crore

A credit team piloted a VLM-based extractor for borrower financials. On one borrower's statements the header said "₹ in crore", but a later schedule said "₹ in lakh". The extractor applied the first unit to every table. The schedule's figures — including contingent liabilities — came out 100 times too large, and the credit memo draft flagged an exposure that didn't exist. A sharp analyst caught it, but only because the number looked absurd; a smaller unit mismatch might have passed. Root cause: units were inferred once per document instead of per table, and no arithmetic cross-check compared schedules with the main statements. Fixes: per-table unit capture with provenance, cross-statement reconciliation rules, and a "unit changed within document" flag routed to review. The lesson applies to every multimodal pipeline: **extraction is a measurement — validate it like one.**

## 8. Design decisions

- Hybrid OCR + VLM with provenance for every value; validation before use.
- Deterministic checks (footing, balancing, units) over model self-checks.
- Multimodal retrieval evaluated on table- and chart-answer questions.
- Computer use only where no API exists, isolated and read-only by default.
- Reports generated from validated structures, never directly from raw documents.

## 9. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| VLM-only extraction | Simplicity, layout understanding | Invented or misread values; weaker provenance |
| OCR-only | Exact characters, cheap | Breaks on complex tables and charts |
| Page-image RAG | Recall on visual documents | Larger indexes, VLM cost at answer time |
| Computer use vs RPA | Adapts to UI changes | Slower, costlier, less deterministic |
| Computer use vs API | Works without integration | Far less reliable and auditable — build the API when volume justifies |

## 10. Industry implementation

Document AI services from the major clouds combine OCR, layout analysis and generative extraction; open models for document parsing and page-image retrieval matured quickly. Computer-use capabilities shipped from major model providers in 2025–26, and agent platforms added managed browser and code-execution sandboxes — AWS AgentCore, for example, lists Browser and Code Interpreter among its services alongside Runtime, Gateway, Identity and Observability. Benchmarks for computer-use agents (such as OSWorld) show rapid progress but also that reliability on long, multi-application tasks remains well below what unattended production use requires — which is why containment and approval matter.

## 📅 Current examples (as of Dec 2026)

- **Document AI:** cloud document-intelligence services, open layout/OCR models (e.g., PaddleOCR, docTR, Docling, Marker-style PDF converters), frontier VLMs.
- **Multimodal retrieval:** ColPali-family page-image retrievers; multimodal embedding models.
- **Computer use / browser:** computer-use capabilities from major model providers; managed browser sandboxes on agent platforms; Playwright-based browser agents.
- **Benchmarks:** OSWorld and WebArena-style suites for GUI and web agents; DocVQA/ChartQA-style suites for documents.

## 11. Hands-on lab

1. Extract tables from three real annual-report PDFs (public companies) with an OCR+layout tool and with a VLM; compare cell-level accuracy against a hand-labeled sample.
2. Add unit capture, footing checks and provenance (page + box) per cell; inject a unit change mid-document and confirm it's flagged.
3. Build multimodal RAG over the same reports; evaluate recall@5 on 30 questions whose answers live in tables or charts, text-only vs page-image retrieval.
4. Run a browser agent in a sandbox against a demo web app; plant an instruction in page text and confirm your containment stops it.

## 12. Architect's take: the banking read

Credit appraisal, trade finance, KYC and regulatory returns are document-heavy, high-stakes processes — exactly where multimodal agents pay off and exactly where unvalidated extraction causes harm. Design for **provenance and validation first**: every number traceable to a page region, every table reconciled, every low-confidence value reviewed. Use computer use as a bridge to legacy systems, not a permanent integration strategy; where volume is meaningful, build the API. Both belong on the shared platform (Ch 36) with the same identity, policy, tracing and evaluation as text agents.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. For extracted numbers, what is cell-level accuracy, and can a reviewer click from any number to its source on the page?
2. What validation rules run before extracted data is used in a decision?
3. Where are we using screen automation instead of an API, and what would the API cost?
4. What can a computer-use agent change, under whose identity, and with what approval?

**Decision cue:** fund document AI with validation and review queues included — extraction without validation moves errors downstream where they're more expensive.

## Governance & security lens

Documents and screenshots carry personal and confidential data; images sent to external VLMs are data transfers needing approval and residency checks. Extracted values used in decisions must keep provenance for audit. Computer-use agents are privileged actors: isolated runtime, dedicated identity, egress limits, approval for changes, full screenshot/action logs, and treatment of on-screen content as untrusted. Governing question: **for any number in an AI-generated report, can we show where it came from, how it was checked, and who approved its use?**

## Interview-ready lines

- "Extraction is a measurement — validate it like one."
- "Every number needs a page and a box."
- "Hybrid OCR plus VLM: exact characters from one, structure from the other."
- "Computer use is a bridge to legacy systems, not an integration strategy."
- "Pixels can carry prompt injection too."

## Interview Questions & Answers

**Q1 [Senior]: When would you use OCR, a layout model or a VLM for document extraction?**

Plain text extraction for native digital PDFs with simple layout; OCR plus a layout model when I need exact characters with coordinates at scale, especially for scans and forms; a VLM when structure and meaning matter — complex tables, charts, varied layouts. For financial documents I'd usually go hybrid: OCR for exact characters and positions, the VLM for structure, and a reconciliation step that flags any value the VLM reports that the OCR doesn't see in that region.

**Q2 [Architect]: Design an agent that extracts tables from a 100-page financial document, reconciles them with SQL and produces an auditable report.**

Classify pages and route them; extract with OCR plus layout for characters and coordinates and a VLM for structure into typed tables with units, periods and per-cell provenance; validate deterministically — footing, balancing, units, periods — and send low-confidence cells to review. Reconcile against SQL through read-only governed tools with tolerances, citing both sources for each variance. Generate the report from validated structures only, with every number linked to its cell and record, groundedness checks on narrative, and human review of variances before finalization. Evaluate cell accuracy, table structure, reconciliation precision and recall, and end-to-end correctness.

**Q3 [Senior]: What is multimodal RAG and why does text-only RAG fail on financial documents?**

Text-only RAG indexes extracted text, which loses table structure, chart content and layout, so questions whose answers live in tables or figures retrieve poorly or get garbled context. Multimodal RAG indexes structures and images directly — extracted tables with metadata, or page images through a vision-language retriever — and passes the relevant page images or tables to a VLM. I'd evaluate it on questions whose answers are in tables and charts, since that's where the gap shows.

**Q4 [Architect]: When is a computer-use agent appropriate in a bank?**

When a legacy or third-party system has no usable API, volume is modest, and the UI changes often enough to break scripted automation. It's not appropriate for high-volume transactional flows or where an API exists. When used, it runs in an isolated environment with a dedicated low-privilege identity and restricted egress, starts read-only, needs approval for any change, never handles visible credentials, and records every screenshot and action. And I'd plan an API for any flow whose volume grows.

**Q5 [Principal]: How can prompt injection reach a computer-use agent, and how do you defend against it?**

Through anything rendered on the screen — web pages, emails, documents, even text inside images — which the agent reads as part of its observation. Defenses are architectural: treat all screen content as untrusted, restrict the agent's environment and network egress to the target systems, keep it read-only by default, require approval for changes, and keep policy checks outside the model at the action boundary. Logging screenshots and actions lets us detect and investigate attempts.

**Q6 [Senior]: How do you evaluate a document-extraction pipeline?**

At several levels: character or field accuracy, cell-level exact match for numbers including units and scale, table-structure accuracy for rows, columns and merged cells, and provenance correctness. Then downstream: reconciliation precision and recall on known variances, and end-to-end correctness of the generated output. I'd segment by document type, scan quality and layout, and track how many values are routed to human review and how often reviewers change them.

**Q7 [Architect]: A VLM occasionally reports numbers that don't appear in the document. What do you do?**

Treat it as hallucination at the extraction layer and design it out. Require every extracted value to carry provenance and check it against OCR tokens in that region; flag mismatches. Add arithmetic validation — footing, balancing, cross-statement checks — that catches inconsistent values regardless of source. Route low-confidence or unverified values to review, and measure the hallucination rate on a labeled set per document type so we know whether changes help.

**Q8 [Principal]: Compare computer-use agents with traditional RPA.**

RPA is deterministic, fast and auditable but brittle — scripts break when screens change and need maintenance. Computer-use agents adapt to layout changes and handle variation, but they're slower, costlier, non-deterministic and less reliable on long multi-step tasks. I'd use RPA or APIs for stable, high-volume flows; computer use for variable, lower-volume tasks on systems without APIs; and either way wrap it with the same identity, approval, logging and evaluation controls.
