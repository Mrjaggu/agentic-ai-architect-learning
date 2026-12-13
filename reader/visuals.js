// The source remains in the lesson snapshot. Enhance it only in the visible reader.
const pipelineRows = [
  ['Build the index', 'Offline · when documents change', [
    ['Ingest', 'Read the source', 'A revised card policy arrives in SharePoint. A worker reads the PDF, records its version and checks whether the file has changed.'],
    ['Parse & chunk', 'Keep clauses intact', 'The parser keeps the fee table with its column headings. The chunk for replacement cards retains its section title and page number.'],
    ['Embed', 'Model v3', 'The embedding model encodes the passage as a vector. Record the model version so searches use the same vector space.'],
    ['Write', 'Publish a version', 'Write the vector, searchable text and metadata under the same chunk ID. Publish the new index version when all three are consistent.']
  ]],
  ['Shared index', 'Three stores linked by chunk ID', [
    ['Vector index', 'Semantic matches', '“I lost my card” can match “replacement after loss” even when the wording differs.'],
    ['Keyword index', 'BM25 matches', 'Exact names such as “Platinum” help distinguish cards with similar benefits but different fees.'],
    ['Metadata', 'Source & access', 'Document ID, page, access rules, content hash and version keep retrieval scoped and citations traceable.']
  ]],
  ['Answer a question', 'Online · every request', [
    ['Prepare query', 'Rewrite & embed', '“What if I lose my Platinum card?” can be rewritten as a replacement-fee query. Encode it with the same v3 model used for the documents.'],
    ['Retrieve', 'Hybrid top-k', 'Search vectors and keywords within the allowed documents. Combine the ranked results and keep the strongest candidates.'],
    ['Build context', 'Rerank & assemble', 'An optional reranker puts the most relevant clauses first. Assemble the passages with source references within the prompt budget.'],
    ['Respond', 'Generate & cite', 'Use the current policy clause to explain the fee and cite the document and page. If the evidence is missing, say so.']
  ]]
];

function flowFigure(title, rows, interactive=false) {
  const figure=el('figure','flow-figure');
  const canvas=el('div','flow-canvas');
  const explanation=el('div','flow-explanation');
  explanation.setAttribute('aria-live','polite');
  let selected;
  rows.forEach(([name,note,steps,parallel],index)=>{
    const lane=el('div','flow-lane');
    const header=el('div','flow-heading');
    header.append(el('strong',null,name),el('span',null,note));
    const nodes=el('div','flow-steps');
    if(parallel || ['Operations','Decision','Quality gate','Lost in the middle','Generation time','Deployment cloud'].includes(name)) nodes.classList.add('alternatives');
    if (name==='Shared index') nodes.classList.add('parallel-stores');
    steps.forEach(([label,detail,example])=>{
      const step=el(interactive?'button':'div','flow-step');
      step.append(el('strong',null,label),el('span',null,detail));
      if(interactive) {
        step.type='button';
        step.setAttribute('aria-pressed','false');
        step.onclick=()=>{
          selected?.setAttribute('aria-pressed','false');
          step.setAttribute('aria-pressed','true');
          selected=step;
          explanation.replaceChildren(el('strong',null,label),el('span',null,example));
        };
      }
      nodes.append(step);
    });
    if(interactive && index>0) {
      const bridge=el('div','flow-bridge',index===1?'↓  Writes to all three stores':'↓  Supplies matches and permissions to retrieval');
      canvas.append(bridge);
    }
    lane.append(header,nodes);
    canvas.append(lane);
  });
  if(interactive) {
    explanation.append(el('strong',null,'Try a card policy example'),el('span',null,'Select a stage to follow a revised policy from PDF to cited answer.'));
    canvas.append(explanation);
  }
  figure.append(canvas);
  visualFrame(figure,canvas,title);
  return figure;
}

// Compact diagrams for flows that previously depended on monospace alignment.
const textFlows = {
  '3-6':['Ingestion under load',[
    ['Intake','Control the rate',[['Source events','Arrive in bursts'],['Durable queue','Survives restarts'],['Workers','Pull at a sustainable rate']]],
    ['Quality gate','Check each document',[['Pass','Chunk and embed'],['Fail','Quarantine for review']]],
    ['Transient errors','429 or 5xx responses',[['Retry','Back off between attempts'],['Retries exhausted','Dead-letter queue'],['Alert','Inspect failed events']]]
  ]],
  '4-4':['Parent and child retrieval',[
    ['Index time','Preserve the original context',[['Document','Split into parent sections'],['Parent store','Keep full sections'],['Child index','Embed small chunks with parent IDs']]],
    ['Query time','Match narrowly, read broadly',[['Search','Match child vectors'],['Look up','Fetch parents by ID'],['Generate','Use full parent sections']]]
  ]],
  '10-1':['Context placement',[
    ['Lost in the middle','Illustrative attention pattern',[['Start','Higher use · rank 1'],['Middle','Lower use'],['End','Higher use · rank 2']]],
    ['Pack from both ends','Place the strongest evidence first and last',[['First position','Rank 1'],['Last position','Rank 2'],['Second position','Rank 3']]]
  ]],
  '14-1':['Agent reasoning loop',[
    ['Repeat until ready','Stop when evidence is sufficient',[['Think','Choose a next step'],['Act','Call a tool'],['Observe','Review the result'],['Decide','Repeat or answer']]]
  ]],
  '20-2':['Request latency',[
    ['Typical request','Illustrative timings',[['Retrieval','10–50 ms'],['Reranking','50 ms–1 s, depending on candidate count and model'],['Generation','Often seconds, usually the largest share']]],
    ['Generation time','Two sources of delay',[['Time to first token','Grows with input length'],['Decoding','Output tokens × time per token']]]
  ]],
  '28-6':['Resolving a conflicting memory',[
    ['Deployment cloud','Two observations',[['AWS · 14 Jan 2026','Confidence 0.90'],['Azure · 2 Mar 2026','Confidence 0.85']]],
    ['Decision','Compare subject, date and source trust',[['Different subject','Keep both facts'],['Newer and at least as trustworthy','Supersede the old fact and retain its history'],['Uncertain conflict','Request human review']]]
  ]],
  '28-9':['Agent memory SDK',[
    ['Operations','Three independent calls',[['remember','Write a fact with scope and optional importance'],['recall','Read by query, scope and optional filters'],['forget','Delete by memory ID and audit the action']]]
  ]],
  '28-10':['Memory service',[
    ['Entry point','Every request',[['AI agent','Calls the SDK'],['Memory SDK','Auth token, retries and batching'],['API gateway','Authentication, tenant limits and validation']]],
    ['Write','Asynchronous · 202 Accepted',[['POST /memories','Queue in SQS'],['Extract','Worker processes facts'],['Persist','DynamoDB']]],
    ['Recall','Synchronous · agent waits',[['POST /recall','Send query'],['Retrieve','Search OpenSearch'],['Resolve','Read facts from DynamoDB']]]
  ]],
  '28-11':['From incident to regression test',[
    ['Reproduce','Capture the exact case',[['User report','Identify failure'],['Golden set','Add the example'],['Regression test','Check new and prior cases']]],
    ['Release','After tests pass',[['Deploy','Update the extraction prompt'],['Verify','Check production traces for recurrence']]]
  ]]
};
function enhanceTopicFlows(article,item) {
  if(item.course.id!=='rag') return;
  const id=item.topic.id;
  if(id==='2-1') {
    const diagram=article.querySelector('.visual-diagram-card');
    const table=article.querySelector('table');
    if(!diagram || !table || !diagram.textContent.includes('INDEXING LIFECYCLE')) return;
    const intro=el('p',null,'Indexing prepares documents when they change. Querying uses the published index to answer each request. The two pipelines can scale independently.');
    const figure=flowFigure('Two pipelines, one shared index',pipelineRows,true);
    const note=el('p',null,'Indexing is throughput-bound. Its workers can process updates in batches or as a stream. Querying is latency-bound because the user waits for every step. Both sides must agree on the embedding model and index version.');
    const toggle=el('details','flow-source');
    toggle.append(el('summary',null,'Original pipeline definitions'),el('pre',null,diagram.querySelector('.mermaid').textContent));
    article.replaceChildren(intro,figure,note,table,toggle);
    return;
  }
  const spec=textFlows[id];
  if(!spec) return;
  const box=article.querySelectorAll('.diagram-box')[id==='10-1'?1:0];
  if(!box) return;
  replaceSketch(box,spec);
}

// Enhance known sketches without guessing whether arbitrary text is a flow.
const agentSketches=[
  ['Deterministic code owns it','Control of execution',[
    ['Who chooses the next step?','Trade-offs',[['Deterministic code','Predictable, auditable and testable'],['Model','Flexible and adaptive, with less predictable execution']],true]
  ]],
  ['USER QUESTION','Knowledge routing',[
    ['Request','Choose the right source',[['User question','Identify the information needed'],['Knowledge router','Select a retrieval strategy']]],
    ['Destinations','One or more sources',[['Vector search','Documents · Ch 10'],['Graph','Relationships · Ch 11'],['SQL','Defined metrics'],['Live APIs','Current state']],true]
  ]],
  ['HOST (agent app)','MCP connections',[
    ['Request path','One client per server',[['Host','Agent app'],['MCP client','Connection'],['MCP server','Capabilities'],['System','Backend']]],
    ['Server capabilities','Available to the client',[['Tools','Actions'],['Resources','Readable data'],['Prompts','Reusable templates']],true]
  ]],
  ['Agent platform ─','MCP gateway',[
    ['Tool request','Every invocation',[['Agent platform','User and agent identity'],['MCP gateway','Check each call'],['Systems','CRM, core banking or data platform']]],
    ['Controls','Enforced at the gateway',[['Authenticate','Who is calling?'],['Authorize','Check entitlements'],['Policy','Rate, budget and data class'],['Audit','Mask arguments and log']]]
  ]],
  ['USER/CONTENT','Where guardrails apply',[
    ['Input','Before execution',[['User content','Incoming request'],['Guardrails','Classify and mark untrusted content'],['Agent','Operate within harness limits']]],
    ['Action','Sandbox and audit each call',[['Authorize','Check user scope'],['Tools','Perform the action'],['Output checks','Leakage, policy and grounding']]]
  ]],
  ['doc-intake NHI','Delegated tool access',[
    ['Identity exchange','A five-minute grant',[['Workload identity','Low-privilege document intake agent'],['Token exchange','Agent token plus user token'],['Delegated call','create_case for operations, on behalf of user U']]],
    ['Expiry','The delegated token records the grant',[['5 minutes','Access expires even without manual revocation']]]
  ]],
  ['L0  Assist','Levels of autonomy',[
    ['Increasing autonomy','From information to bounded action',[['L0 · Assist','AI informs, human acts'],['L1 · Suggest','AI proposes, human decides'],['L2 · Approve','AI waits for approval'],['L3 · Autonomous','AI acts in scope, humans audit']]]
  ]],
  ['Channels (app / web / branch console)','Enterprise request flow',[
    ['Entry','Carry identity and entitlements',[['Channels','App, web or branch'],['API','Serve fast requests directly'],['Queue and workers','Persist slow jobs and stream progress']]],
    ['Routing','Rules first, model fallback',[['RAG','Policy and product questions'],['Workflow','Card blocks or disputes'],['Agent','Checkpointed investigations']],true],
    ['Shared services','Guardrails, traces, evaluations, budgets and a kill switch',[['Knowledge','Hybrid search, graph, SQL and live APIs'],['Tools','MCP gateway checks identity, permissions and audit']],true]
  ]]
];
function replaceSketch(box,spec) {
  const original=el('details','flow-source');
  original.append(el('summary',null,'View original example'));
  box.replaceWith(flowFigure(...spec),original);
  original.append(box);
}

// Move the actual figure into the dialog so marker IDs and interactive state stay unique.
function visualFrame(card,content,label) {
  if(card.classList.contains('visual-frame')) return;
  card.classList.add('visual-frame');
  const bar=el('div','visual-toolbar');
  const viewport=el('div','visual-scroll');
  viewport.tabIndex=0;
  viewport.setAttribute('role','region');
  viewport.setAttribute('aria-label',label);
  const controls=el('div','visual-tools');
  function tool(text,title,action) {
    const btn=el('button',null,text);
    btn.type='button';
    btn.title=title;
    btn.setAttribute('aria-label',title);
    btn.onclick=action;
    controls.append(btn);
    return btn;
  }
  let zoom=1;
  function scale(value) {
    zoom=Math.min(3,Math.max(.5,value));
    if(zoom===1) {
      content.style.removeProperty('width');
      content.style.removeProperty('zoom');
    } else {
      if (!content.style.width) content.style.width=content.getBoundingClientRect().width+'px';
      content.style.zoom=String(zoom);
    }
    reset.textContent=Math.round(zoom*100)+'%';
    minus.disabled=zoom<=.5;
    plus.disabled=zoom>=3;
  }
  const minus=tool('−','Zoom out',()=>scale(zoom-.25));
  const reset=tool('100%','Reset zoom',()=>scale(1));
  const plus=tool('+','Zoom in',()=>scale(zoom+.25));
  const expand=tool('Expand','Expand diagram',()=>{
    const modal=card.closest('dialog');
    if(modal) {modal.close();return;}
    scale(1);
    const dialog=el('dialog','visual-dialog');
    dialog.setAttribute('aria-label',label);
    const anchor=document.createComment('figure');
    card.before(anchor);
    document.body.append(dialog);
    dialog.append(card);
    expand.textContent='Close';
    expand.setAttribute('aria-label','Close diagram');
    expand.title='Close diagram';
    dialog.onclose=()=>{
      scale(1);
      anchor.replaceWith(card);
      expand.textContent='Expand';
      expand.setAttribute('aria-label','Expand diagram');
      expand.title='Expand diagram';
      dialog.remove();
      if(card.isConnected) expand.focus({preventScroll:true});
    };
    dialog.onclick=e=>{if(e.target===dialog) dialog.close();};
    dialog.showModal();
    expand.focus({preventScroll:true});
  });
  bar.append(el('strong',null,label),controls);
  content.before(bar,viewport);
  viewport.append(content);
}
function prepareVisuals(section) {
  section.querySelectorAll('.svg-figure, .visual-diagram-card, .diagram-box').forEach(card=>{
    if(card.classList.contains('visual-frame') || card.closest('.flow-source')) return;
    const content=card.querySelector('.mermaid, svg, pre');
    if(!content) return;
    if(content.matches('pre')) {
      const sketch=agentSketches.find(([start])=>content.textContent.trim().startsWith(start));
      if(sketch) {replaceSketch(card,sketch.slice(1));return;}
    }
    const kind=content.matches('svg')?'Architecture diagram':content.matches('pre')?'Worked example':
      content.textContent.trim().startsWith('sequenceDiagram')?'Sequence diagram':'Flow diagram';
    visualFrame(card,content,kind);
  });
}
function diagramSource(raw) {
  // Mermaid renders literal backslash-n in legacy labels. Split long cluster
  // captions at a semantic boundary instead of letting them cover the next group.
  return raw.trim().replace(/\\n/g,'<br/>').replace(
    /^(\s*subgraph\s+\w+)\["?([^"\]\n]+)"?\]\s*$/gm,
    (_,prefix,name)=>prefix+'["'+(name.length>26?name.replace(' — ','<br/>'):name)+'"]');
}
let diagramReady=false;
let diagramSerial=0;
async function drawChart(node) {
  const raw=node.textContent;
  node.dataset.rendering='true';
  try {
    const {svg}=await mermaid.render('courseChart'+(++diagramSerial),diagramSource(raw));
    node.innerHTML=svg;
    const graphic=node.querySelector('svg');
    const natural=graphic.viewBox.baseVal.width;
    graphic.style.width='100%';
    graphic.style.minWidth=Math.ceil(natural*.82)+'px';
    graphic.style.maxWidth=Math.ceil(natural*1.12)+'px';
    graphic.removeAttribute('height');
    node.dataset.rendered='true';
  } catch (error) {
    node.textContent=raw;
    node.classList.add('diagram-fallback');
    console.warn('Showing original diagram source',error);
  } finally {
    delete node.dataset.rendering;
  }
}
// A reader track can hide a whole section until it is explicitly opened.
const pendingCharts=new ResizeObserver(entries=>{
  for(const {target,contentRect} of entries) {
    if(!contentRect.width || !target.isConnected) continue;
    pendingCharts.unobserve(target);
    if(!target.dataset.rendered && !target.dataset.rendering) drawChart(target);
  }
});
function renderDiagrams(section) {
  prepareVisuals(section);
  if(!diagramReady) return;
  for(const node of section.querySelectorAll('.mermaid:not([data-rendered]):not([data-rendering])')) {
    if(node.getClientRects().length) drawChart(node);
    else pendingCharts.observe(node);
  }
}
document.addEventListener('DOMContentLoaded',()=>{
  if(!window.mermaid) return;
  mermaid.initialize({
    startOnLoad:false,theme:'base',suppressErrorRendering:true,
    themeVariables:{fontFamily:'IBM Plex Sans, Arial, sans-serif',fontSize:'16px',
      primaryColor:'#eef0ff',primaryTextColor:'#172033',lineColor:'#687b96',
      secondaryColor:'#e6f6f4',tertiaryColor:'#f4f6fa'},
    flowchart:{htmlLabels:false,curve:'basis',nodeSpacing:38,rankSpacing:48,diagramPadding:16,padding:14},
    sequence:{wrap:true,actorMargin:42,messageMargin:38}
  });
  diagramReady=true;
  renderDiagrams(topicNavigation ? coursePage : portal.hidden ? secs[cur] : portal);
});
document.addEventListener('toggle',event=>{
  if(event.target.matches('details[open]')) renderDiagrams(event.target);
},true);
window.addEventListener('hashchange',()=>document.querySelector('dialog.visual-dialog[open]')?.close());
