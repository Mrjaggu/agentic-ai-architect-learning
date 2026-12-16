"""Editorial additions applied on every handbook import. Original topic URLs stay stable."""
from html import escape
import re


def enrich(lessons):
    def original(n, key):
        return next(t for t in lessons[n-1]['topics'] if t['id']==key)

    def add(n, slug, title, paragraphs, exercise, answer, source=None, tags=()):
        topics=lessons[n-1]['topics']
        body=''.join('<p>'+p+'</p>' if not p.startswith('<') else p for p in paragraphs)
        body+=f'<details class="recap"><summary>Check yourself · {exercise}</summary><p>{answer}</p></details>'
        if source:
            name,url=source
            body+=f'<p>Further reading · <a href="{url}" target="_blank" rel="noopener">{name} ↗</a></p>'
        pos=next((i for i,t in enumerate(topics) if t['id']=='interview-corner'),len(topics))
        topics.insert(pos,dict(id=slug,title=title,tags=['Deep dive',*tags],body=body))

    metrics=original(17,'17-2')
    metrics['body']=re.sub(r'<li><strong>Recall@k</strong>.*?</li>',"""
<li><strong>Hit@k</strong> asks whether at least one relevant item appears in the first k results. Average the binary outcome across queries to get hit rate.</li>
<li><strong>Recall@k</strong> divides the number of distinct relevant items found in the first k results by the number of relevant items in the gold set. With a single relevant item this equals Hit@k. For multi-source answers, measure whether every required fact is supported too. See the <a href="#rag/17/evidence-lab">evidence lab</a>.</li>""",metrics['body'],count=1)
    funnel=original(17,'17-7')
    funnel['body']=funnel['body'].replace('Recall@k</strong> — was the correct chunk retrieved at all?', 'Evidence coverage</strong> — did the candidate set contain all required facts?').replace('RECALL@k — was the right\\nchunk retrieved at all?', 'COVERAGE — were all required\\nfacts retrieved?')
    t=original(8,'8-2')
    t['body']=t['body'].replace('stored forever','reused until the content or encoding configuration changes').replace('There is nothing query-independent to cache. It must run fresh for every (query, chunk) pair at request time.', 'A standalone document vector cannot reproduce this joint score. Repeated identical pairs can reuse scores if model, input and configuration versions match.')
    t=original(8,'8-4')
    t['body']=t['body'].replace('The full retrieval-precision spectrum, cost rising with quality: <strong>keyword search → bi-encoder → ColBERT → cross-encoder → LLM reranker.</strong>', 'Compare keyword search, bi-encoders, ColBERT, cross-encoders and LLM rerankers on your own data. There is no universal quality ranking. Exact codes can favor lexical search, and a costly reranker may lose relevant candidates.')
    t=original(8,'interview-corner')
    t['body']=t['body'].replace('the precision spectrum keyword → bi-encoder → ColBERT → cross-encoder → LLM, cost rising with quality', 'compare quality against lexical, dense, ColBERT and cross-encoder baselines at a fixed latency budget')
    t=original(5,'5-4')
    t['body']=t['body'].replace('the golden set is reusable forever','reuse a versioned golden set, refreshing labels as policies, languages and query patterns change')
    t=original(14,'14-3')
    t['body']=t['body'].replace('Log the full trajectory for debugging','Trace tool names, redacted inputs, evidence IDs, timings and stop reasons for debugging')
    add(4,'late-chunking','Late chunking · what changes before pooling?',[
        'A synthetic card policy opens with “Platinum travel card”. Two paragraphs later the text says “It includes one replacement per year.” A chunk containing only the second sentence has lost the identity of “it”.',
        '<h3>Where context enters the vector</h3>',
        'With early chunking, encode each span separately. With late chunking, encode the larger document first. Map character boundaries to token offsets, exclude padding and special tokens, then average contextual token states within each span. Normalize if your similarity metric needs it. A hosted API that returns only one pooled vector per document cannot perform this operation for you.',
        'Suppose the two token states in a toy span are (1, 0) and (0, 1). Their mean is (0.5, 0.5). If surrounding text changes the second state to (1, 1), the mean becomes (1, 0.5) even though the span text is unchanged. That is why a heading edit can invalidate several neighboring vectors.',
        '<h3>How a controlled comparison works</h3>',
        'Freeze the corpus, chunk boundaries and query set. Compare independent chunks, title-prefixed chunks and late pooling. Score pronoun-heavy queries separately from exact product codes. Track evidence recall, refresh time and cost per changed document. Preserve the parent heading in displayed evidence because contextual vectors alone cannot resolve the pronoun for the generator.'
    ],'What if the document exceeds the encoder window?', 'Encode overlapping windows within a single permission boundary. Assign each span to one window with adequate surrounding context, record its offsets and test boundary cases. Compare against the cheaper title-prefix baseline.',('Late Chunking','https://arxiv.org/abs/2409.04701'))
    add(8,'maxsim','ColBERT and MaxSim · score two candidates by hand',[
        'A single-vector index compresses each passage to one point. A late-interaction model saves multiple document token vectors. At query time each query token selects its strongest document-token match. Add those maxima to rank passages.',
        '<table><thead><tr><th>Query token</th><th>Passage A similarities</th><th>Passage B similarities</th></tr></thead><tbody><tr><td>replacement</td><td>0.93, 0.12</td><td>0.71, 0.18</td></tr><tr><td>waiver</td><td>0.20, 0.11</td><td>0.21, 0.80</td></tr></tbody></table>',
        'A scores 0.93 + 0.20 = 1.13. B scores 0.71 + 0.80 = 1.51. B wins because both terms have a good match. The maxima may come from unrelated sentences. Even “no waiver” can match “waiver”, so the final answer still needs evidence for the relationship and negation.',
        '<h3>Size the serving path</h3>',
        'At one million passages × 120 token vectors × 128 dimensions × 2 bytes, raw storage is 30.72 GB before compression, indexing and replication. One 768-dimensional FP16 vector per passage would use 1.536 GB. These are illustrative shapes. Measure the actual retained token count and compression ratio.',
        'Try hybrid retrieval followed by MaxSim on a shortlist. Vary shortlist size and chart candidate recall, final nDCG and p95 latency. Compare against a cross-encoder under the same latency limit.'
    ],'Can a better reranker recover a missing passage?', 'Only if the passage reaches its candidate set. Compare recall before reranking with coverage after reranking to locate the loss.',('ColBERT','https://arxiv.org/abs/2004.12832'),['Table'])
    add(14,'evidence-plan','Agentic retrieval · plan dependent searches and stop safely',[
        'A customer asks “Which replacement fee applied in May, and did it change in June?” A search for the whole sentence may return only the newest schedule. Start by identifying the product, region and year. Ask for missing information when it changes the answer.',
        '<div class="visual-diagram-card"><div class="mermaid">flowchart TD\n A[Resolve product and dates] --&gt; B[May schedule]\n A --&gt; C[June schedule]\n B --&gt; D{Both periods covered?}\n C --&gt; D\n D --&gt;|Yes| E[Compare and cite both]\n D --&gt;|No| F[Target the missing period]\n F --&gt; G[Recheck or report the gap]</div></div>',
        'Run independent period searches concurrently. If the product code comes from an earlier lookup, wait for it before launching either search. Carry the same authorization scope into every branch. Keep a record per claim with product, effective period, source ID, clause and amount.',
        'For an example budget, allow two initial searches and one targeted retry. If June returns May’s expired version, retry against the June circular register. Stop when both claims have valid evidence, the deadline is reached or the new search repeats the same evidence. Never interpret missing June evidence as “unchanged”.',
        'Benchmark against a single hybrid search on simple and comparative questions. Record complete evidence coverage, unsupported claims, calls per answer and wall-clock p95. Parallel calls can reduce elapsed time while increasing cost.'
    ],'May takes 180 ms and June takes 310 ms. What is the parallel search time?', 'About 310 ms plus dispatch and merge overhead if capacity is available. A serial plan takes 490 ms. Neither estimate includes planning, retry or generation.',('Microsoft Learn · Agentic retrieval','https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview'),['Diagram'])
    add(16,'visual-evidence','Visual document RAG · retrieve a page, verify a cell',[
        'Imagine a scanned fee grid with two card variants, two customer classes and a footnote. A text extractor can retain every number while losing the column associations. Correct OCR alone would still produce a wrong answer.',
        '<table><thead><tr><th>Example variant</th><th>Standard</th><th>Preferred</th></tr></thead><tbody><tr><td>Classic</td><td>₹200</td><td>₹100</td></tr><tr><td>Platinum</td><td>₹400</td><td>₹250*</td></tr></tbody></table>',
        '* Synthetic example. The preferred Platinum amount applies only on the first replacement. A second replacement requires a separate rule.',
        'Index searchable text and rendered pages under the same document version and page ID. A ColPali-style retriever compares query token vectors with visual patch vectors. Fuse page rankings after resolving text chunks to page IDs so ten chunks from one page do not count as ten independent votes.',
        'For the selected page, verify the row label, column heading, currency and footnote together. Retain the cell coordinates and parent page for review. A patch similarity map suggests where to inspect. It cannot establish the binding between a footnote and a value.',
        'Score page Recall@5, exact cell accuracy conditional on a correct page, and end-to-end answers with valid citations. If page recall is high but cells are wrong, inspect cropping and header reconstruction before changing the retriever.'
    ],'Which amount applies to a second preferred Platinum replacement?', 'The grid alone cannot answer. Retrieve the exception schedule or explain that the applicable rate is absent. Neither ₹250 nor ₹400 is established for that case.',('ColPali','https://arxiv.org/abs/2407.01449'),['Table'])
    lab="""required = {"base_fee", "waiver", "effective_date"}
evidence = {
    "A": {"base_fee"}, "B": {"waiver"},
    "C": {"effective_date"}, "D": {"base_fee"},
}
gold = {"A", "B", "C", "D"}

def score(ranked, k=3):
    found = set(ranked[:k]) & gold
    facts = set().union(*(evidence[x] for x in found))
    return (int(bool(found)), len(found) / len(gold),
            len(facts & required) / len(required), required <= facts)

for ranked in ["ADB", "ABC", "AXY", "XYZ"]:
    print(ranked, score(ranked))

assert score("ADB") == (1, .75, 2/3, False)
assert score("ABC") == (1, .75, 1, True)"""
    add(17,'evidence-lab','Evidence coverage lab · when Recall@k hides a missing fact',[
        'A fee question needs a base amount, a waiver rule and an effective date. Passages A and D both state the base amount. B describes the waiver. C establishes the date. X, Y and Z are distractors. Assume every gold passage has already passed access and validity checks.',
        'Predict the winner between ADB and ABC at k = 3. Run the Python below without any packages. Each output gives hit, passage recall, fact coverage and whether the full evidence set is present.',
        '<pre><code class="language-python">'+escape(lab)+'</code></pre>',
        'Both runs have a hit, 75% passage recall and a first relevant rank of one. Only ABC covers every required fact. For ADB the date is missing, even though every retrieved passage is relevant. A diversity-aware reranker could help if C was available in its input.',
        '<h3>Turn this into a release test</h3>',
        'Replay identical questions against both versions. Check evidence before reranking, after reranking and after context trimming. For each question, record which stage first loses a required fact. Split by document type, language and number of required facts. Keep unanswerable queries separate and measure unsupported answers on those cases.',
        'Now remove C from the supplied context and ask the generator again. If it still states a date, inspect whether another passage supports it. With no supporting evidence, a correct guess still fails grounding.'
    ],'Why does ABC pass with only 75% passage recall?', 'D is an alternative source for the same fact as A. In real labels, record acceptable alternatives and dependencies explicitly. Evidence coverage measures sufficiency of the inputs, not correctness of the generated answer.',tags=['Code','Lab'])
    add(17,'paired-evaluation','Release decisions · paired evaluation and judge calibration',[
        'Suppose a candidate fixes 12 of 100 questions and breaks 8 previously correct ones. The other 80 outcomes are unchanged. The gain is four percentage points. That average hides both the severity of the regressions and the uncertainty around the estimate.',
        'For each query, compute candidate pass minus baseline pass. The values are +1, 0 or −1. Resample these paired differences with replacement, compute their mean for each sample and inspect the middle 95% of means. If several turns belong to one conversation, resample whole conversations to preserve dependence.',
        '<h3>Calibrate the judge on the failure you care about</h3>',
        'Have reviewers label individual claims against cited spans. Hide model identities and reverse the order of candidate answers on a subset. If humans find 20 unsupported claims and the judge flags 15 of them plus 5 supported claims, its unsupported-claim recall is 15/20 and precision is 15/20. Both equal 75% here for different reasons.',
        'Use deterministic checks for exact numbers, missing citation IDs and date windows. Reserve semantic judgments for support and relevance. Inspect disagreement by language and product. Freeze judge version, rubric and evaluation set when comparing releases.',
        'A release rule might require positive evidence of a quality gain, no new critical failures and an acceptable p95. Set those criteria before examining the candidate.'
    ],'Would you deploy on the four-point gain alone?', 'No. Review the eight regressions and the paired interval. A serious policy error can block release even if the overall gain is statistically convincing.')
    add(19,'temporal-rag','Temporal RAG · effective dates, corrections and historical replay',[
        'A support team asks which fee applied on 10 June. An auditor asks what the assistant could have known on 10 June. A backdated correction makes these different questions.',
        '<table><thead><tr><th>Synthetic rule</th><th>Effective from</th><th>Known from</th><th>Fee</th></tr></thead><tbody><tr><td>A</td><td>1 May</td><td>1 May</td><td>₹300</td></tr><tr><td>B</td><td>1 June</td><td>1 June</td><td>₹250</td></tr><tr><td>C corrects B</td><td>1 June</td><td>15 June</td><td>₹200</td></tr></tbody></table>',
        'Assume C explicitly supersedes B for the same product and region. Looking back on 20 June, C gives ₹200 for the 10 June event. Replaying knowledge available on 10 June yields B and ₹250. To establish what a particular assistant actually answered, inspect its saved response and retrieval trace.',
        '<h3>Represent two clocks</h3>',
        'Store a validity interval for the business rule and a recorded interval for each version of that belief. On 15 June, close B’s recorded interval and insert C. Preserve the prior record. Use half-open intervals so an exact boundary belongs to only one version.',
        '<pre><code class="language-sql">WHERE valid_from &lt;= :event_at\n  AND (valid_to IS NULL OR :event_at &lt; valid_to)\n  AND recorded_from &lt;= :known_at\n  AND (recorded_to IS NULL OR :known_at &lt; recorded_to)</code></pre>',
        'Apply product, region and permitted-source filters as well. Rank eligible passages by relevance. If two authorities conflict with no defined precedence, surface the conflict. Test cutover timestamps, late arrivals and cache keys that omit the requested date.'
    ],'Why can a recency boost fail?', 'A newer document can concern a different period or product. First establish which rules apply. Recency can then break a tie among eligible sources.',('TimelyRAG · temporal retrieval research','https://arxiv.org/abs/2609.11572'),['Table','Code'])
    add(22,'mixed-language','Multilingual retrieval lab · Hinglish, product codes and speech errors',[
        'Create a small test set around the same synthetic request. Compare “Is the annual fee waived for P7?”, “P7 ka annual fee maaf hai kya?” and “पी सेवन का सालाना शुल्क माफ है क्या?” Keep the expected product, fee type and authoritative clause identical.',
        'Preserve the original utterance alongside a normalized search form. Use a curated alias map for product names, protecting codes, amounts, dates and negation. If “P seven” could refer to two products, request clarification before giving a product-specific answer.',
        'Compare three runs on exactly the same utterances. First use multilingual dense retrieval. Then add lexical search over aliases. Finally add a translated query branch and fuse ranked lists by passage ID. Log cases where translation changes an identifier or turns a question about a waiver into a claim that it applies.',
        '<h3>Separate speech recognition from retrieval</h3>',
        'Run each call twice with a human transcript and the ASR transcript. If the same system finds the correct clause for 46 of 50 reference transcripts but only 39 of 50 ASR transcripts, the observed difference is 14 percentage points. Review matched pairs to find which errors caused losses or accidental gains.',
        'Report product-code preservation, complete evidence coverage, answer language and added latency separately. A fluent response in Hindi can still cite the wrong English policy.'
    ],'What if both transcripts miss the clause?', 'Check index coverage and the expected product mapping first. Then compare lexical and vector candidates before fusion. Improving ASR alone cannot repair a missing indexed policy.',tags=['Lab'])
    from rag_engineering import extend
    extend(lessons)
    return lessons
