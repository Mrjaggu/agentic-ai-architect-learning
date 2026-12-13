"""Part IX. These lessons live in the integrated reader and survive a re-import."""
from html import escape
from pathlib import Path

SOURCES = [
    ('Faiss index families', 'https://github.com/facebookresearch/faiss/wiki/Faiss-indexes'),
    ('RocketQA', 'https://arxiv.org/abs/2010.08191'),
    ('Microsoft GraphRAG', 'https://microsoft.github.io/graphrag/cli/'),
    ('Debezium event handling', 'https://debezium.io/documentation/reference/stable/transformations/event-flattening.html'),
    ('Faiss tuning', 'https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index'),
    ('ColBERT', 'https://arxiv.org/abs/2004.12832')
]

def extend(lessons):
    def lesson(number, title):
        if any(l['id']==number for l in lessons):
            raise ValueError(f'Resolve companion lesson ID collision: {number}')
        lessons.append(dict(id=number,title=title,module='Part IX — Production RAG engineering',topics=[]))

    def topic(key,title,text,question,answer,flow='',code=''):
        current=lessons[-1]
        n=current['id']
        name,url=SOURCES[n-29]
        tags=['Deep dive']
        body=''.join('<p>'+part.strip()+'</p>' for part in text.strip().split('\n\n'))
        if flow:
            tags.append('Diagram')
            body+='<div class="visual-diagram-card"><div class="mermaid">flowchart TD\n'+escape(flow)+'</div></div>'
        if code:
            tags+=['Lab','Code']
            body+='<pre><code class="language-python">'+escape(code.strip())+'</code></pre>'
        body+=f'<details class="recap"><summary>Check yourself · {question}</summary><p>{answer}</p></details>'
        body+=f'<p>Further reading · <a href="{url}" target="_blank" rel="noopener">{name} ↗</a></p>'
        current['topics'].append(dict(id=key,title=f'{n}.{len(current["topics"])+1} {title}',tags=tags,body=body))

    lesson(29,'Vector indexes · HNSW, IVF-PQ and sharding')
    topic('hnsw','How HNSW finds a neighbor',"""
A synthetic bank holds millions of policy clauses. The query “P7 replacement waiver” has a vector. Exact search compares it with every eligible vector. Use this slower result as your reference before introducing approximation.

<strong>Trace the walk.</strong> Imagine an upper layer where the entry node is 0.82 units from the query. A shortcut reaches a node at 0.31. Descend when no neighboring node improves the distance. At the bottom, maintain promising candidates and a bounded set of best results. A slightly worse candidate at 0.34 may lead to a neighbor at 0.05. A greedy walk that discards it too early can miss that neighbor.

<strong>Separate three controls.</strong> M influences connectivity and memory. efConstruction controls how widely the builder explores when adding nodes. efSearch controls query-time exploration. Increasing efSearch can improve recall on an existing graph. Changing construction parameters generally requires rebuilding it.

Hold the embeddings, metric and authorized candidate pool constant. If approximate and exact results agree but neither retrieves the waiver, investigate representation and chunking before increasing the search budget.
""",'Exact and ANN share 9 of 10 results. Is the answer supported?', 'ANN recall is 90%. The missing item might be the only waiver clause. Measure fact coverage separately.')
    topic('ivfpq','IVF and product quantization by hand',"""
<strong>IVF narrows the scan.</strong> Train coarse centroids on representative vectors and assign each vector to a list. At query time search the nearest nprobe lists. With 800 million vectors and 65,536 balanced lists, 32 probes examine roughly 390,625 codes. A popular product can make the actual list distribution highly uneven.

<strong>PQ reduces the bytes per comparison.</strong> Split a 768-dimensional vector into 96 groups of eight dimensions. Each group has a learned codebook of 256 representative subvectors. Store one byte per group. In residual IVF-PQ, encode the difference from the coarse centroid. At query time, look up distances to codewords and sum them instead of reconstructing every full vector.

<strong>Two independent failure modes.</strong> If the correct vector lives in an unvisited list, increase probes or revise the coarse partition. If it was scanned but quantization displaced it, retrieve a larger shortlist and rescore from original vectors. Budget for those originals wherever they live.

Compare Flat, IVFFlat and IVFPQ using the same training sample and coarse centroids. Match nprobe and record recall before and after rescoring.
""",'How many bytes does one 96-group, 8-bit code use?', '96 bytes, plus an ID and index overhead. A 64-bit ID adds eight bytes. This excludes codebooks and any original vectors.')
    topic('shards','Lab · merging distributed top-k',"""
With comparable exact scores, the global top k must be inside the union of each shard’s local top k. A missing item would have at least k better items on its own shard. Use a stable tie-breaker and apply the same eligibility rules before selection.

Run this example. The two strongest results live on the same shard. A coordinator that splits k evenly across shards loses one of them. Replicas can also return duplicate IDs, so deduplicate before final ranking and refill when necessary.

At scale, compare routing by tenant with scatter-gather. Measure the slowest shard per request. A missing shard makes the result partial. For a fee decision, return an explicit incomplete result if the missing partition could contain a governing exception.
""",'Can increasing the merge size repair an unvisited shard?', 'No. Route to a healthy replica or return a partial result. Approximate local search also weakens the exact top-k guarantee.',code="""
shards = [[(.99,'fee'),(.98,'waiver')],[(.85,'faq'),(.61,'terms')]]
def merge(local_k):
    return sorted([r for s in shards for r in s[:local_k]], reverse=True)[:2]
print(merge(1), merge(2))
assert merge(2)[1][1] == 'waiver'
""")

    lesson(30,'Training retrievers · contrastive learning and distillation')
    topic('contrast','What a hard negative changes',"""
Train on a query, a supporting passage and competing passages. For one positive, the contrastive loss is <code>log(1 + Σ exp((negative_score − positive_score) / temperature))</code>. It rewards separation within the candidate set.

Take a positive score of 0.80 and temperature 0.10. A parking policy scoring 0.10 yields loss 0.0009. A similar P8 policy scoring 0.75 yields 0.4741. The second pair gives the model a stronger reason to distinguish product codes. Run the loss function in Lesson 34.

In-batch negatives reuse other queries’ positives as competitors. If two questions share the same waiver clause, naive batching teaches the model to push valid evidence away. Mask known positives or train with multiple positives. Lowering temperature magnifies both useful distinctions and labeling errors.
""",'Why can a larger batch hurt?', 'It can introduce more unrecognized positives, especially when templates repeat. Audit candidate collisions by canonical policy and clause ID.')
    topic('mining','Mine negatives without teaching the wrong rule',"""
<strong>Freeze a split first.</strong> Keep near-duplicate policies and paraphrases together. Hold out a later publication window and an unseen product family. Split before mining so validation examples never enter the training pool.

Mine the top 50 lexical and dense candidates for each training query. Remove known positives. Label confusions by product, date, geography and exception. A P7 fee paragraph may be useful partial evidence for a waiver question. Mark it as a complementary passage rather than an automatic negative.

Mix reviewed hard examples with random negatives. Retrain, remine and inspect the errors newly introduced by each round. Keep effective-date filtering deterministic even when the model learns temporal language. Score exact codes and multilingual paraphrases separately.
""",'What if the candidate is an identical clause from another edition?', 'Check effective dates and equivalence. Mask valid alternatives. Do not force the encoder to infer a hidden version field.',
flow="""A[Training queries] --> B[Lexical candidates]
A --> C[Dense candidates]
B --> D[Remove known positives]
C --> D
D --> E{Review label}
E -->|Relevant| F[Add positive]
E -->|Ambiguous| G[Hold out]
E -->|Wrong clause| H[Hard negative]""")
    topic('distill','Lab · distill a cross-encoder into a retriever',"""
A cross-encoder jointly reads a query and passage. Use it offline to score reviewed pairs. A student bi-encoder can learn the difference between teacher scores for a positive and a negative. Margin MSE squares the gap between the student and teacher margins.

Here the teacher prefers the waiver by 0.6 while the student prefers it by 0.1. The squared error is 0.25. The code performs one gradient step on the scores to expose the direction of learning. A training framework would backpropagate through the encoder weights.

Match score scales before training. A cosine student cannot reproduce arbitrarily large logit margins. Compare the frozen baseline, hard-negative training and distillation on the same held-out set. Re-embed the corpus for each changed document encoder and keep the matching query encoder with the index.
""",'Does lower training loss prove better search?', 'No. Evaluate held-out evidence recall, downstream answer support and latency. A teacher can encode systematic errors.',code="""
positive, negative = .5, .4
target = .9 - .3
error = (positive - negative) - target
print(round(error**2, 3))
positive -= .1 * 2 * error
negative += .1 * 2 * error
assert abs((positive - negative) - target) < abs(error)
""")

    lesson(31,'GraphRAG · communities, query planning and updates')
    topic('communities','From extracted entities to communities',"""
Suppose complaint reports connect P7 cards, replacement requests and missed waivers. Another group links delivery delays, branch handoffs and courier failures. A shared “card” node can make these look like one topic.

Normalize aliases against product IDs before merging entities. Store every relationship with supporting document version, span, effective interval and extraction confidence. Keep the directed typed graph for factual paths. For community detection, explicitly choose a weighted projection and document what direction or type information is lost.

Leiden alternates local node moves, refinement and aggregation to improve a partition objective. Hierarchical pipelines can recursively partition large groups. Compare resolutions by inspecting whether reviewers can name coherent themes and trace each summary back to evidence. Downweight ubiquitous hub terms and rerun to check stability.
""",'Does community membership prove a causal connection?', 'No. A cluster reflects the projection and edge weights. Verify causal claims against source passages.')
    topic('scope','Route local, global and mixed questions',"""
<strong>Local.</strong> “Which exception applies to P7?” Resolve P7, traverse the relevant waiver edges and fetch the supporting text. Cap depth and relation types. Verify the final wording against the original clause.

<strong>Global.</strong> “What themes recur across complaints?” Select a community level, generate evidence-backed partial summaries, deduplicate overlapping cases and reduce the supported themes. Retain minority findings even if they do not win a frequency vote.

<strong>Mixed.</strong> “Which common failure affects P7?” Discover candidate themes globally, then validate them against P7-specific paths. If the request asks for exact counts, use a deduplicated structured aggregation. Summaries alone are a poor counting mechanism.
""",'What should the evaluation set contain?', 'Local questions with labeled paths, global questions with expected themes and mixed questions with a deliberately misleading popular theme.',
flow="""A[Question] --> B{Scope}
B -->|Entity| C[Local graph paths]
B -->|Corpus| D[Community reports]
B -->|Count| E[Structured aggregation]
C --> F[Verify sources]
D --> F
E --> F""")
    topic('updates','Lab · invalidate graph evidence after a correction',"""
A circular changes its waiver rule. A stale answer can survive in an edge, an entity description, a community report or a cached response. Maintain a reverse dependency index from each source version to the derived objects that cite it.

The example computes the transitive set of objects to recheck. It does not delete each object blindly. A second source may still support the edge. Recompute from remaining valid evidence, flag dependent reports as stale and serve verified passages until replacement reports are ready.

A new edge can change the partition itself. Compare membership and report coverage before publishing the replacement graph. Rebuild a wider region when the affected community changes substantially. A permission change must also invalidate derived summaries that expose restricted facts.
""",'Why keep a visited set?', 'Shared dependencies and cycles otherwise schedule duplicate work or never terminate.',code="""
dependents = {'policy-v1': ['edge'], 'edge': ['report','answer'],
              'report': ['answer']}
pending, seen = ['policy-v1'], set()
while pending:
    key = pending.pop()
    if key not in seen:
        seen.add(key)
        pending.extend(dependents.get(key, []))
assert seen == {'policy-v1','edge','report','answer'}
print(sorted(seen))
""")

    lesson(32,'Distributed ingestion · CDC, replay and document versions')
    topic('snapshot','Close the gap between snapshot and stream',"""
A full policy export starts at noon. At 12:03 a waiver is deleted while its old row is still waiting to be embedded. Starting change capture only after the export finishes can lose that deletion.

Use the source connector’s coordinated snapshot and log position protocol. Establish a consistent boundary, retain changes from that boundary and replay them after the baseline. Monitor log retention against the worst-case snapshot and recovery duration. If the required log range expires, rebuild from a fresh boundary.

Carry source, document ID, operation, revision, event ID and access-policy version in each event. Keep event ordering per document where supported. Broker offsets across partitions do not establish global order. A content hash detects duplicate bytes but cannot distinguish which version is newer.
""",'The same PDF now has different permissions. Can you skip it?', 'The embedding may be reusable. Propagate the new access metadata, invalidate affected results and verify visibility before acknowledging the change.')
    topic('workers','Separate parallel processing from publication',"""
Parsing a 500-page scan and processing a two-line correction have different resource needs. Put durable queues between extraction, embedding and publication. Batch embeddings by token count, record retries and measure the oldest waiting event, not only the queue length.

Stage chunks under a versioned key such as <code>policy/42/v7/chunk/3</code>. A manifest records expected chunks and checksums. Publish only after vector, lexical and metadata writes are verified. A conditional update advances the active version only if no newer revision has already won.

Independent stores cannot all switch atomically by assumption. Resolve the active manifest at read time, reject stale candidates and refill if necessary. Fence late workers using the current source revision. Track partial failures in a repair queue.
""",'Version 8 finishes before version 7. What should the slow worker do?', 'Its publication check fails. Keep v8 active, record the skipped revision and collect orphan staging data later.',
flow="""A[Change log] --> B[Versioned jobs]
B --> C[Parse and embed]
C --> D[Verify all stores]
D --> E{Revision still current?}
E -->|Yes| F[Publish manifest]
E -->|No| G[Discard staged version]""")
    topic('deletes','Rehearse deletion and recovery',"""
Process revisions 1, 2, delete 3, delayed update 2. If deletion removes the high-water mark as well as the document, the replay can resurrect old content. Persist the most recent revision and deletion status separately from the searchable payload.

Distinguish a source deletion event from a Kafka tombstone used for log compaction. Check what the configured connector and transformations actually emit. Preserve enough revision metadata for consumers to reject a stale update. Define retention with the source replay window and organizational deletion requirements in mind.

<strong>Exercise.</strong> Modify the lab in Lesson 34 to apply a delete before the first create event. Replay the create and verify no clause returns. Then simulate a process restart. The in-memory example loses its revision map. A durable implementation must restore that state before accepting replay.
""",'Which freshness metric catches a failing shard?', 'Track per-partition time from source commit to verified query visibility, including deletion probes. A global average can hide a stalled partition.')

    lesson(33,'Capacity planning · 100 million documents')
    topic('storage','Translate documents into a storage budget',"""
Use decimal units and explicit assumptions. A corpus of 100 million documents averaging eight chunks produces 800 million vectors. At 768 dimensions and four bytes per component, one uncompressed copy needs 2,457.6 GB. A primary and one replica need 4,915.2 GB.

For a graph with 64 allocated base-layer neighbor slots of four bytes each, the illustrative base links add 204.8 GB per copy. Upper layers, allocator overhead, IDs, metadata and text are additional. Measure actual resident bytes with representative data.

With 96-byte PQ codes and 8-byte IDs, two copies require 166.4 GB for those fields alone. Keep original vectors in the budget if you rescore. A blue/green migration with two fully replicated raw-vector generations temporarily needs 9,830.4 GB just for vectors.
""",'What if overlap increases the average to ten chunks?', 'One billion vectors. Raw storage for two copies rises to 6,144 GB, a 25% increase. Recheck build time and retrieval duplication too.')
    topic('throughput','Size ingestion and query workers independently',"""
At an assumed sustained 20,000 chunks per second, embedding 800 million chunks takes 40,000 seconds, about 11.1 hours. This is a lower bound for a full build when embedding is the bottleneck. An eight-hour window requires at least 27,778 chunks per second across every sustained stage.

Now assume 500 logical queries per second, four shard searches per query and 100 shard searches per second per worker at saturation. At a target 70% utilization, the arithmetic minimum is <code>ceil(500 × 4 / 70) = 29</code> workers. A replica serves an alternative copy. Do not multiply traffic by replication unless the system actually sends duplicate reads.

If a zone failure removes one third of capacity, 15 workers in each of three zones leave 30 in the surviving two. This estimate assumes balanced routing and eligible replicas. Placement or memory may require more. Benchmark under concurrent updates and cold caches.
""",'What if 20% of requests issue two extra searches each?', 'Average query plans rise from 1 to 1.4 searches before sharding. Demand becomes 2,800 shard searches per second and requires 40 workers at the same target utilization.')
    topic('tail','Lab · why shard p95 is not request p95',"""
A request waits for the slowest of four independent shards. If each shard finishes within 80 ms with probability 0.95, all four do so with probability 0.95 raised to the fourth power, about 81.45%. This is already below a 95% request target before network and merge time.

Run the calculation for 1, 4 and 16 shards. Shared queues, network events and cache invalidation violate independence. Use actual end-to-end traces for the production estimate.

<strong>Load-test deliverable.</strong> Replay normal, hot-product, selective-filter and ingestion-burst workloads. For each, record p50, p95, p99, timeout rate, complete evidence coverage, cost per supported answer and index lag. Repeat after losing one replica. Find where latency or coverage first breaches the agreed target.
""",'Can you add the individual stage p95 values to obtain end-to-end p95?', 'No. The slowest observations need not occur on the same requests. Measure the distribution of request-level totals.',code="""
for shards in (1, 4, 16):
    print(shards, round(.95**shards, 4), round(.95**(1/shards), 5))
# Columns: fan-out, probability all meet deadline,
# required per-shard probability for a 95% request target.
""")

    lesson(34,'Capstone · build and evaluate a policy assistant')
    topic('contract','Define the evidence contract before coding',"""
A synthetic bank receives “What is the P7 replacement fee and when is it waived?” The answer needs two facts. A P8 rule is out of scope. An older P7 version is superseded. Two copies of the same fee do not establish the waiver.

<strong>Expected behavior.</strong> Return an extractive answer with a versioned citation per required fact. If the selected evidence is missing or contradictory, return REVIEW. The lab takes a validated product and required fact list as inputs. It uses token-set overlap, measured as intersection divided by union, so every decision can be inspected.

Before running the code, predict the output at k=2 and k=3. The index contains two identical fee passages and one waiver. Inspect which query terms give the duplicates a higher score. Then ask whether increasing k always solves this failure.
""",'Where is the generation step?', 'The program assembles exact evidence sentences and citations. This deterministic generator establishes a baseline against which to test a later LLM.')
    source=(Path(__file__).resolve().parents[1]/'labs'/'rag-platform.py').read_text()
    topic('run','Lab · run the complete Python reference implementation',"""
Copy the code into <code>rag-platform.py</code> and run <code>python3 rag-platform.py</code> with Python 3.10 or later. It uses only the standard library and synthetic records. The repository also contains <code>labs/rag-platform.py</code>.

The first lines reproduce Lessons 30 and 33. At k=2 expect REVIEW. At k=3 expect INR 200 and the first-replacement waiver with separate citations. After deleting the waiver, a replay of its earlier revision must leave the answer incomplete.

Read the returned IDs before reading the answer. A correct amount from the wrong product is a retrieval failure even if the text sounds convincing.
""",'Why keep the failed k=2 case in the tests?', 'It captures the baseline failure. After implementing deduplication, update the expected behavior and retain a test that still requires REVIEW when the waiver truly is absent.',code=source)
    topic('release','Extend the lab and defend a release decision',"""
<strong>Experiment 1 · duplicates.</strong> Overfetch, collapse exact duplicates within a product and version, then take the first k distinct passages. Preserve all provenance IDs. Verify the fee and waiver now fit at k=2. Repeat with near-duplicates that differ by a negation. A similarity threshold alone can discard the exception.

<strong>Experiment 2 · contradiction.</strong> Add a second active fee of INR 250 under a different document ID. Set k high enough to expose both. The current answer function should return REVIEW. Shrink k until the conflicting passage falls outside the window. This demonstrates why absence of contradiction in top-k cannot certify the truth of a policy. Consult the authoritative version registry.

<strong>Experiment 3 · production path.</strong> Replace the toy retriever with lexical and vector candidates, combine rankings and rescore the shortlist. Enforce permissions before retrieval and verify source versions at answer time. Keep the extractive path as a control. Add an LLM only after defining claim-level citation checks, timeout handling and an abstention path.

<strong>Submit a design review.</strong> Include the index and model versions, replay tests, unsupported-answer counts, coverage by language, latency percentiles, capacity assumptions and a rollback trigger. The toy corpus cannot establish production quality or throughput.
""",'What should trigger an immediate investigation?', 'Examples include a revoked clause still being returned, conflicting policy versions being silently combined or a citation pointing to a different product. Reproduce the exact trace and add a regression case before release.')
