// Interview tools share local progress with the course reader.
const rubric=[
  ['Requirements',10,'Name the users, scope, peak load and service objective.'],
  ['Architecture',20,'Trace a request through components and justify each boundary.'],
  ['Model selection',15,'Compare a baseline and a model using task evidence.'],
  ['Capacity',10,'Calculate demand and vary one assumption.'],
  ['Reliability',10,'Explain timeout, retry, reconciliation and fallback.'],
  ['Security and governance',15,'Show who authorizes a tool and who can stop it.'],
  ['Evaluation',10,'Check the external outcome and define a release gate.'],
  ['Cost and trade-offs',10,'Price a successful outcome and reject an alternative.']
];
const caseLibrary=COURSES.find(c=>c.id==='system').lessons.filter(l=>l.id>0);
const practiceHistory=()=>JSON.parse(localStorage.getItem('practice:history')||'[]');
function action(label,handler,cls='btn-quiet') {
  const b=el('button',cls,label);
  b.type='button'; b.onclick=handler;
  return b;
}
function mountRound(root) {
  const box=root.querySelector('[data-round]');
  if(!box) return;
  const id=Number(box.dataset.round);
  const board=!!box.dataset.board;
  const key='practice:'+id+(board?':board':':design');
  const duration=(board?15:60)*60;
  const state=JSON.parse(localStorage.getItem(key)||'null') || {seconds:duration,ratings:[],notes:''};
  const persist=()=>localStorage.setItem(key,JSON.stringify(state));
  const clock=el('strong','clock');
  const remaining=()=>state.end?Math.max(0,Math.ceil((state.end-Date.now())/1000)):state.seconds;
  const start=action('',()=>{
    state.seconds=remaining();
    state.end=state.end?null:Date.now()+state.seconds*1000;
    persist();tick();
  });
  function tick(){
    const t=remaining();
    clock.textContent=t?Math.floor(t/60)+':'+String(t%60).padStart(2,'0'):'Time is up';
    start.textContent=state.end?'Pause':t===duration?'Start timer':'Resume';
    start.disabled=!t;
  }
  tick();
  const interval=setInterval(()=>{if(!box.isConnected)clearInterval(interval);else tick();},1000);
  const tools=el('div','actions');
  tools.append(clock,start,action('Reset timer',()=>{state.end=null;state.seconds=duration;persist();tick();}),link('#calculators','Capacity tools'));
  const notes=el('textarea');
  notes.rows=5; notes.value=state.notes;
  notes.placeholder='Assumptions, architecture, trade-offs and evidence. Use synthetic data only.';
  notes.setAttribute('aria-label','Practice notes');
  notes.oninput=()=>{state.notes=notes.value;persist();};
  box.append(el('h3',null,board?'15-minute review board':'60-minute design round'),tools,notes,el('p',null,'Draft saved in this browser. Score each dimension from 1 (missing) to 3 (explained) to 5 (quantified and defended).'));
  const result=el('strong');
  const save=action('Record attempt',()=>{
    const history=practiceHistory();
    history.push({id,board,time:Date.now(),ratings:[...state.ratings],score:score()});
    localStorage.setItem('practice:history',JSON.stringify(history));
    state.seconds=remaining();state.end=null;persist();tick();
    save.disabled=true;result.textContent='Saved · '+score()+'/100';
  },'btn-primary');
  const score=()=>Math.round(rubric.reduce((sum,[,w],i)=>sum+(state.ratings[i]||0)*w/5,0));
  function refresh(){
    const count=state.ratings.filter(Boolean).length;
    save.disabled=count!==rubric.length;
    result.textContent=count===rubric.length?score()+'/100':count+' of 8 rated';
  }
  const inputs=rubric.map(([label,w,tip],i)=>{
    const row=el('label','rating-line');
    const input=el('select');
    input.add(new Option('Rate',''));
    for(let j=1;j<=5;j++)input.add(new Option(j+'/5',j));
    input.value=state.ratings[i]||'';
    input.onchange=()=>{state.ratings[i]=Number(input.value);persist();refresh();};
    const text=el('span');text.append(el('strong',null,label+' · '+w+'%'),el('span',null,tip));
    row.append(text,input);box.append(row);return input;
  });
  refresh();
  const end=el('div','actions');
  end.append(result,save,action('New attempt',()=>{
    if(!confirm('Clear this draft and its ratings? Saved scores will remain.'))return;
    state.notes=notes.value='';state.ratings=[];state.seconds=duration;state.end=null;
    inputs.forEach(i=>i.value='');persist();refresh();tick();
  }),link('#readiness','View progress →'));
  box.append(end);
}
function readiness() {
  const history=practiceHistory();
  const review=loadSet('reviewQuestions').size;
  const unique=new Set(history.map(h=>h.id)).size;
  portal.append(el('p','lead',unique+' of '+caseLibrary.length+' cases attempted · '+history.length+' scored rounds · '+review+' questions flagged for review'));
  if(history.length){
    const recent=history.slice(-5);
    portal.append(el('h2',null,'Recent strengths and gaps'));
    rubric.map(([label,,tip],i)=>({label,tip,value:recent.reduce((a,h)=>a+h.ratings[i],0)/recent.length}))
      .sort((a,b)=>a.value-b.value).forEach(({label,tip,value})=>{
        portal.append(el('p',null,label+' · '+value.toFixed(1)+'/5 — '+tip));
      });
    portal.append(el('h2',null,'Latest attempts'));
    choices(history.slice(-10).reverse().map(h=>['#system/'+h.id+(h.board?'/defense':'/brief'),caseLibrary.find(c=>c.id===h.id).title,h.score+'/100 · '+(h.board?'Board':'Design')+' · '+new Date(h.time).toLocaleString()]));
  }
  choices([['#design','Choose a mock interview'],['#interview','Review questions'],['#plan','30-day plan']]);
}
function designLibrary() {
  choices([['#system','Learn system design'],['#system/5/learn','Guided voice assistant'],['#board','Architecture review board'],['#ch41','Original eight worked cases'],['#readiness','My scorecards']]);
  boardLibrary(true);
}
function boardLibrary(mock=false){
  const search=el('input','case-search');
  search.type='search';search.placeholder='Search domains and cases';search.setAttribute('aria-label',search.placeholder);
  const list=el('div','choices');
  search.oninput=()=>{
    list.replaceChildren();
    const matches=caseLibrary.filter(c=>(c.module+' '+c.title).toLowerCase().includes(search.value.trim().toLowerCase()));
    if(!matches.length)list.append(el('p',null,'No matching cases.'));
    matches.forEach(c=>{
      const a=link('#system/'+c.id+(mock?'/brief':'/defense'),'');
      a.append(el('strong',null,c.title),el('span',null,c.module+(mock?' · 60 min →':' · 15 min →')));list.append(a);
    });
  };
  portal.append(search,list);search.oninput();
}
function calculators(){
  const specs=[
    ['Token demand',[['Concurrent sessions',5000],['Seconds per turn',40],['Model calls per turn',2.5],['Input tokens per call',3000],['Output tokens per call',200],['Prefix reuse %',60,0,100]],
      ([s,t,c,i,o,h])=>[['Calls/s',s/t*c],['Input tokens/s',s/t*c*i],['Uncached input tokens/s',s/t*c*i*(1-h/100)],['Output tokens/s',s/t*c*o]],
      'Sessions ÷ turn interval × calls per turn. Prefix reuse estimates compute savings. Check provider billing separately.'],
    ['GPU capacity',[['Input tokens/s',240000],['Output tokens/s',12000],['Prefill tokens/s/GPU',30000],['Decode tokens/s/GPU',1500],['Target utilization %',75,1,100],['KV GiB available per GPU',12],['Layers',32],['KV heads',8],['Head dimension',128],['Bytes per element',2],['Live tokens per sequence',4096]],
      ([i,o,p,d,u,g,l,h,a,b,t])=>{const kv=2*l*h*a*b*t;return [['Dedicated prefill GPUs',Math.ceil(i/p*100/u)],['Dedicated decode GPUs',Math.ceil(o/d*100/u)],['KV MiB per sequence',kv/2**20],['Ideal sequences per GPU',Math.floor(g*2**30/kv)]];},
      'Dedicated pools use measured phase throughput × utilization. KV = 2 × layers × KV heads × dimension × bytes × tokens. Assumes one unsharded cache. Validate mixed loads and failover separately.'],
    ['Latency budget',[['Deadline ms',2000],['Speech endpoint ms',350,0],['Retrieval ms',180,0],['Policy lookup ms',120,0],['Queue and first token ms',420,0],['Additional tokens',20,0],['ms per token',30],['Delivery ms',120,0]],
      ([limit,s,r,p,q,n,t,d])=>{const elapsed=s+Math.max(r,p)+q+n*t+d;return [['Critical path ms',elapsed],['Remaining budget ms',limit-elapsed]];},
      'Retrieval and policy lookup overlap. Other stages run serially. Negative headroom means the scenario misses its target. Measure p95 on complete traces.'],
    ['Cost per outcome',[['Daily requests',100000],['Input tokens/request',3000,0],['Output tokens/request',200,0],['₹ per million input',80,0],['₹ per million output',320,0],['Extra full attempts %',10,0],['Other daily costs ₹',5000,0],['Verified success %',90,1,100]],
      ([n,i,o,a,b,r,f,s])=>{const total=n*(i*a+o*b)/1e6*(1+r/100)+f;return [['₹ per day',total],['₹ per 30 days',total*30],['₹ per verified success',total/(n*s/100)]];},
      'Illustrative prices. Enter daily hosting, review, monitoring and evaluation costs together. Extra attempts are assumed to consume the same tokens.']
  ];
  specs.forEach(([title,fields,compute,help])=>{
    const card=el('section','recap');const grid=el('div','calc-grid');const out=el('output','calc-results');
    const inputs=fields.map(([label,value,min=.000001,max])=>{
      const row=el('label',null,label);const input=el('input');input.type='number';input.min=min;input.step='any';input.value=value;input.required=true;
      if(max!=null)input.max=max;
      input.oninput=update;row.append(input);grid.append(row);return input;
    });
    function update(){
      out.replaceChildren();
      if(inputs.some(i=>!i.validity.valid)){out.textContent='Check the highlighted values and percentage ranges.';return;}
      for(const [name,value] of compute(inputs.map(i=>i.valueAsNumber))){
        out.append(el('span',null,name+' · '+value.toLocaleString('en-IN',{maximumFractionDigits:4})));
      }
    }
    update();card.append(el('h3',null,title),grid,out,el('p',null,help));portal.append(card);
  });
}
function failureDrills(){
  const drills=[
    ['Unknown financial outcome','The reversal API timed out after dispatch. The ledger is temporarily unavailable.','Send a fresh reversal','Hold and reconcile by operation ID','A timeout leaves the posting state unknown. Persist pending status and verify a single ledger effect before release.','#governance/47'],
    ['Permission drift','A cached policy summary was built before the employee changed teams.','Recheck authority and invalidate affected summaries','Return cached text until TTL expires','The cache must respect current access. Verify that revoked evidence disappears from citations and summaries.','#rag/32/deletes'],
    ['GPU loss','Half the speech pool is unavailable. Interactive and batch work share it.','Keep admission unchanged','Defer batch work and bound live admission','Measure first-result delay and dropped sessions. Preserve human handling when recommendations are unavailable.','#inference/2'],
    ['Stale agent memory','A summary retains an old address after the user corrected it.','Reload canonical state and reconfirm','Trust the most recent summary','Check version and provenance. Confirm no write used the old value after compaction.','#inference/5'],
    ['Evaluation regression','A judge upgrade raises the score but human reviewers find more unsupported answers.','Freeze promotion and compare judges blind','Promote on the new aggregate','Compare both on identical fixtures. Measure false passes and slice by language.','#system/28'],
    ['Tool contract drift','A paused run resumes after a tool changes the unit of an amount.','Reuse the old approval because the field is numeric','Pin the old contract or revalidate terms','Verify the schema version, business semantics and approval fingerprint before allowing a call.','#system/29']
  ];
  const passed=loadSet('practice:drills');
  const status=el('p','lead');portal.append(status);
  function report(){status.textContent=passed.size+' of '+drills.length+' drills solved';}
  report();
  drills.forEach(([name,fact,a,b,why,url],i)=>{
    const card=el('section','recap');const result=el('p');result.setAttribute('aria-live','polite');
    const options=el('div','actions');
    [a,b].forEach((label,j)=>options.append(action(label,()=>{
      const ok=j===[1,0,1,0,0,1][i];
      result.textContent=(ok?'Correct. ':'Try again. ')+why;
      if(ok){passed.add(i);localStorage.setItem('practice:drills',JSON.stringify([...passed]));report();}
    })));
    card.append(el('h3',null,name),el('p',null,fact),options,result,link(url,'Study this failure →'));portal.append(card);
  });
}
function sourceTracker(){
  const entries=[
    ['RBI · Model Risk Management','3 Dec 2026 · Final guidance','For covered regulated entities. Check scope and applicable directions first. Review §§53–56 for tool limits, prior authorization, access reviews, traceability and human oversight.','https://www.rbi.org.in/scripts/bs_viewcontent.aspx?Id=5240','#governance/45'],
    ['RBI · Responsible Adoption of AI','10 Dec 2026 · Voluntary guidance','Read §§137–144 for autonomy, connected tools and control independent of the agent. Review customer recourse in §§151–154 and continuity in §§162–164. Existing binding requirements continue to apply.','https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13782&Mode=0','#governance/47'],
    ['Agent evaluation','Industry practice','Check actual external outcomes separately from execution traces. Re-run a case where the assistant claims a change without a receipt.','https://www.anthropic.com/research/demystifying-evals-for-ai-agents','#system/28'],
    ['PagedAttention','Serving research','Compare reserved and live KV memory under variable sequence lengths. Measure fragmentation under the actual runtime.','https://arxiv.org/abs/2309.06180','#inference/2'],
    ['Speculative decoding','Serving research','Measure accepted tokens and target verification overhead under production load.','https://arxiv.org/abs/2211.17192','#inference/3']
  ];
  const seen=loadSet('practice:sources:2026-12-16');
  entries.forEach(([name,type,desc,url,target])=>{
    const card=el('section','recap');const controls=el('div','actions');
    const check=el('input');check.type='checkbox';check.checked=seen.has(url);
    check.onchange=()=>{if(check.checked)seen.add(url);else seen.delete(url);localStorage.setItem('practice:sources:2026-12-16',JSON.stringify([...seen]));};
    const label=el('label');label.append(check,' Reviewed');
    controls.append(link(url,'Primary source ↗'),link(target,'Related lesson →'),label);
    card.append(el('small',null,type),el('h3',null,name),el('p',null,desc),controls);portal.append(card);
  });
}

function technicalRound(){
  const rounds=[
    ['GPU scheduling','Why can throughput rise while first-token latency deteriorates?', 'A 64k prompt arrives while 100 users are decoding. Which work would you admit?', 'How would you rule out a KV bottleneck before buying GPUs?', 'Batching amortizes overhead but increases waiting. Cap long prefill work per iteration and reserve room for active decode. Replay the same arrivals and compare queue time, prefill, cache occupancy, evictions and inter-token p99 at matched goodput.','#inference/2'],
    ['Retrieval','Your top five results are all relevant. Why might the answer still be unsupported?', 'Two sources repeat a fee while the waiver is absent. What do you measure?', 'What if the waiver is present before reranking but missing after prompt assembly?', 'Measure required facts at each stage. Dedupe equivalent passages while retaining provenance. Compare coverage before reranking, after reranking and after truncation. Test whether removing one required source changes the answer to an abstention.','#rag/17/evidence-lab'],
    ['Agent transactions','What state survives a worker crash during a fee reversal?', 'A retry starts before the first response arrives. Which worker can post?', 'What if the provider has no idempotency key?', 'Persist immutable intent and an operation key before dispatch. Use conditional ownership and provider deduplication when available. Without it, ambiguous attempts must enter reconciliation. An application lock cannot prove whether a remote posting occurred.','#governance/47/exercise'],
    ['Voice AI','How do you locate an error in a multilingual real-time nudge?', 'The transcript missed an English product name inside Tamil speech. What is your control?', 'A secondary recognizer fixes it but doubles latency. When should it run?', 'Compare human and ASR transcripts on the same calls. Isolate product recall from nudge precision. Route selected uncertain spans to a second pass only within a latency budget. Report missed opportunities and false nudges by language.','#system/5'],
    ['Model migration','Can you compare a new model under live traffic without triggering duplicate writes?', 'One tenant uses a different tool schema. How do you isolate regressions?', 'What if a rollback encounters a workflow started under the candidate?', 'Use inert tools or recorded fixtures in shadow mode. Compare final intended state per tenant and schema version. Pin in-flight runs or perform explicit state migration with reapproval where action semantics changed.','#inference/6']
  ];
  const box=el('section','feature');
  portal.append(box);
  function play(row){
    const [name,...parts]=row;
    let i=0;
    const next=action('Next constraint',()=>{
      i++;
      if(i===3){
        next.remove();
        box.append(el('h3',null,'What a strong answer covers'),el('p',null,parts[3]),link(parts[4],'Study this scenario →'));
      }else{
        next.before(el('h3',null,'Follow-up '+i),el('p',null,parts[i]));
        if(i===2) next.textContent='Reveal reference answer';
      }
    },'btn-primary');
    box.replaceChildren(el('small',null,name),el('h2',null,parts[0]),next);
  }
  const buttons=el('div','actions');
  rounds.forEach(row=>buttons.append(action(row[0],()=>play(row))));
  box.before(buttons);play(rounds[0]);
  choices([['#ch40/level-1','Full technical question bank'],['#ch40/scoring-rubric','Interview rubric']]);
}
