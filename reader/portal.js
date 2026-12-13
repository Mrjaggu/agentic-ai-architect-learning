// Hash routes share the reader's chapter data, progress and search.
const portal = document.getElementById('portal');
const menu = document.getElementById('menuToggle');
const nav = document.getElementById('siteNav');
const catalog = META.filter(m => m.id.startsWith('ch'));
const destinations = {
  rag: ['The RAG Architect’s Handbook', '27 lessons across eight parts, plus an agent memory capstone. Follow a document from ingestion to a cited answer, then test the system under production conditions.'],
  overview: ['Courses', 'Choose a reading path or explore the full curriculum.', 'M3 5Q8 3 12 6Q16 3 21 5V19Q16 17 12 20Q8 17 3 19ZM12 6V20'],
  interview: ['Interview prep', 'Practise by level, reveal model answers and revisit difficult questions.', 'M3 4H21V17H10L5 21V17H3ZM7 9H17M7 13H13'],
  projects: ['Projects', 'Build a banking agent in six milestones or choose a portfolio project.', 'M3 6H10L12 8H21V20H3ZM9 12L7 14L9 16M15 12L17 14L15 16'],
  design: ['System design', 'Work through architecture cases across banking, voice AI, healthcare and retail.', 'M9 3H15V9H9ZM12 9V13M5 16V13H19V16M2 16H8V21H2ZM16 16H22V21H16Z'],
  labs: ['Hands-on labs', 'Run Python examples or jump straight to a chapter exercise.', 'M8 3H16M10 3V10L4 20H20L14 10V3M8 14H16'],
  challenges: ['Architecture challenges', 'Choose an approach, test your assumptions and defend the trade-offs.', 'M12 3L21 12L12 21L3 12ZM12 8V13M12 16V16.2'],
  resources: ['Resources', 'Browse diagrams, review key concepts and plan your interview practice.'],
  diagrams: ['Architecture library', 'Open a diagram in the chapter that explains it.'],
  plan: ['30-day interview plan', 'Allow 30–45 minutes a day. Explain your answer aloud before opening the solution.']
};
function closeMenu() {
  nav.classList.remove('open');
  menu.setAttribute('aria-expanded','false');
}
menu.onclick = () => menu.setAttribute('aria-expanded', String(nav.classList.toggle('open')));
document.addEventListener('click', e => { if (e.target !== menu) closeMenu(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
function markNav(key) {
  for (const a of nav.children) {
    if (a.hash === '#' + key) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
}
function link(href, label, cls) {
  const a = el('a', cls, label);
  a.href = href;
  if (href.startsWith('https:')) { a.target = '_blank'; a.rel = 'noopener'; }
  return a;
}
function tiles(keys) {
  const box = el('div','tiles');
  keys.forEach(key => {
    const [name,desc,path] = destinations[key];
    const a = link('#'+key,'','tile');
    a.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg><span aria-hidden="true">↗</span>`;
    a.append(el('h3',null,name),el('p',null,desc));
    box.append(a);
  });
  return box;
}

// Exploded isometric view of a request moving through the banking agent.
function stackArt() {
  const layer = (y, color, label, id, content) => `
    <a href="#${id}" aria-label="Explore ${label}" transform="translate(0 ${y})" style="color:${color}">
      <path d="M36 62L176 126L316 62V73L176 137L36 73Z" fill="currentColor" opacity=".75"/>
      <path d="M36 62L176 0L316 62L176 126Z" fill="var(--panel)" stroke="currentColor" stroke-width="1.6"/>
      <path d="M36 62L176 0L316 62L176 126Z" fill="currentColor" opacity=".08"/>
      <g fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round">${content}</g>
      <path d="M317 62H344" stroke="currentColor"/><circle cx="344" cy="62" r="3" fill="currentColor"/>
      <text x="355" y="67" fill="var(--ink)">${label}</text>
    </a>`;
  return `<svg class="stack" viewBox="0 0 490 330" role="group" aria-label="Explore three architecture layers">
    <defs><pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="var(--border-strong)"/></pattern></defs>
    <rect width="485" height="330" fill="url(#dots)" opacity=".52"/>
    ${layer(174,'var(--teal)','Data & tools','ch13',[120,176,232].map(x=>`<g transform="translate(${x} 61)"><ellipse rx="20" ry="9"/><path d="M-20 0V17A20 9 0 0 0 20 17V0M-20 8A20 9 0 0 0 20 8"/></g>`).join(''))}
    ${layer(94,'var(--amber)','Policy','ch14','<path d="M176 34L221 50Q220 78 176 93Q132 78 131 50ZM156 62L173 72L198 51"/>')}
    ${layer(14,'var(--accent)','Routing','ch12','<path d="M106 62H246M176 32V92" stroke-dasharray="4 3"/>'+[[106,62],[246,62],[176,32],[176,92],[176,62]].map(([x,y])=>`<ellipse cx="${x}" cy="${y}" rx="14" ry="7" fill="var(--panel)"/>`).join(''))}
    </svg>`;
}
// The companion reader uses #chNN, including #ch28 for the bonus capstone.
const ragBase = 'https://mrjaggu.github.io/RAG-learning/';
const ragParts = [
  ['Foundations', ['Why RAG exists', 'Indexing and query lifecycles']],
  ['Indexing', ['Ingestion and parsing', 'Chunking strategies', 'Embeddings and fine-tuning', 'Vector stores and ANN search']],
  ['Retrieval', ['Hybrid search and fusion', 'Reranking', 'Query transformation']],
  ['Generation', ['Context assembly and grounded prompting', 'Faithfulness, abstention and citations']],
  ['Advanced RAG', ['Self-RAG', 'Corrective RAG', 'Agentic RAG', 'GraphRAG', 'RAPTOR, multi-hop and multimodal retrieval']],
  ['Evaluation', ['RAG metrics, golden sets and LLM judges']],
  ['Production', ['Production RAG architecture', 'Index freshness and drift', 'Latency, caching and routing', 'Access control and compliance', 'Multilingual and multi-region RAG']],
  ['Interview mastery', ['Debugging scenarios', 'Rapid-fire glossary and interview pitfalls', 'Enterprise RAG design round', 'Four worked design rounds', 'Multilingual support chatbot on AWS']],
  ['Bonus capstone', ['Building an AI agent memory platform']]
];
const ragLessons = ragParts.flatMap(([,titles])=>titles);
const relatedRag = {
  ch08:[10,11], ch09:[28], ch10:[3,4,7,8], ch11:[15], ch12:[9,14],
  ch17:[17], ch18:[20], ch19:[21], ch33:[17], ch40:[23,24], ch41:[25,26,27]
};
function ragUrl(n) { return ragBase + '#ch' + String(n).padStart(2,'0'); }
function ragLink(n) {
  return link(ragUrl(n), n + ' · ' + ragLessons[n-1] + ' ↗');
}
function connectHandbook() {
  for (const [id,numbers] of Object.entries(relatedRag)) {
    const glance = chapter(id).querySelector('.glance-links');
    if (!glance) continue;
    const row = el('aside','related-rag');
    row.append(link('#rag','RAG handbook →'));
    numbers.forEach(n=>row.append(ragLink(n)));
    glance.after(row);
  }
}
function handbook() {
  const actions = el('div','actions');
  actions.append(link(ragUrl(1),'Start lesson 1 ↗','btn-primary'),link(ragBase,'Open handbook ↗','btn-quiet'));
  portal.append(actions,el('p',null,'Lessons open in a new tab. The handbook tracks its own reading progress.'));
  portal.append(el('h2',null,'Where should I start?'));
  choices([
    [ragUrl(4),'A policy clause gets cut in half','Lesson 4 · Chunking ↗'],
    [ragUrl(14),'The agent needs to decide what to retrieve','Lesson 14 · Agentic RAG ↗'],
    [ragUrl(17),'An answer looks right but lacks evidence','Lesson 17 · Evaluation ↗'],
    [ragUrl(26),'I have a system design interview','Lesson 26 · Worked design rounds ↗']
  ]);
  portal.append(el('h2',null,'Browse all lessons'));
  let offset = 0;
  ragParts.forEach(([part,titles],i)=>{
    const group = el('details','recap rag-part');
    const first = offset+1;
    const last = offset+titles.length;
    const range = first===last ? 'Lesson '+first : 'Lessons '+first+'–'+last;
    group.append(el('summary',null,part+' · '+range));
    group.open = i===0;
    titles.forEach(()=>group.append(ragLink(++offset)));
    portal.append(group);
  });
  portal.append(el('h2',null,'Apply it to the banking agent'));
  choices(['ch10','ch11','ch12','ch09'].map(id=>['#'+id,META[idxOf(id)].title,'Enterprise AI · '+META[idxOf(id)].label+' →']));
}

function renderHome() {
  const last = META[idxOf(localStorage.getItem('lastChapter'))];
  const hero = el('section','welcome');
  const intro = el('div');
  intro.append(el('small',null,'Enterprise AI architecture'), el('h1',null,'Design, build and defend AI systems.'));
  intro.append(el('p',null,'Follow one banking agent from its first tool call to deployment. Practise the design decisions you’ll face in production and interviews.'));
  const actions = el('div','actions');
  actions.append(link(last ? '#'+last.id : '#overview',last ? 'Resume '+last.label+' →' : 'Start learning →','btn-primary'),link('#projects','Explore projects','btn-quiet'),link('#interview','Interview prep','btn-quiet'));
  intro.append(actions);
  if (last) intro.append(el('p','resume',last.title));
  hero.append(intro);
  hero.insertAdjacentHTML('beforeend',stackArt());
  const counts = el('div','counts');
  [[catalog.length-1,'chapters + primer'],[DASH.paths.length,'reading paths'],[DASH.interview.questions,'interview questions'],[DASH.projects.length,'portfolio projects']].forEach(([n,t])=>{
    const stat = el('div'); stat.append(el('strong',null,n), t); counts.append(stat);
  });
  const companion = link('#rag','','companion');
  companion.append(el('strong',null,'The RAG Architect’s Handbook'),el('span',null,'27 lessons + a bonus capstone'),el('b',null,'Browse lessons →'));
  portal.append(hero,counts,companion,el('h2',null,'What would you like to do today?'),tiles(['overview','interview','projects','design','labs','challenges']));
  const feature = el('section','feature');
  feature.append(el('small',null,'Architecture challenge  /  10 min'),el('h2',null,'One customer, two requests, 50 agents'),
    el('p',null,'“I was charged twice. Can you check and convert the purchase to EMI?” Sketch the routing and decide when a financial action can proceed.'));
  const solution = el('details');
  solution.append(el('summary',null,'Compare your approach'),el('p',null,'Split the two intents. Let the model propose routes, then use a policy step to run the read-only lookup first. Hold conversion while the charge is disputed or ambiguous. Verify eligibility and obtain confirmation for the exact transaction and terms. Use an idempotency key and reconcile uncertain results before retrying.'),link('#ch40/simulation-4','Practise the 50-agent review →'));
  feature.append(solution);
  portal.append(feature,el('h2',null,'Choose your reading path'));
  const paths = el('div','tiles');
  DASH.paths.forEach(p=>{
    const a = link('#'+(nextUnread(p.chapters)||p.chapters[0]),'','tile');
    a.append(el('h3',null,p.label+' →'),el('p',null,p.blurb));
    a.onclick = e => { if (!e.metaKey && !e.ctrlKey) setTrack(p.id); };
    paths.append(a);
  });
  portal.append(paths);
  const project = el('section','feature');
  project.append(el('small',null,'Featured project  /  Python'),el('h2',null,'Build the Enterprise Banking Agent'),el('p',null,'Run locally or in Colab. Reproduce a failure, fix it and verify the result at each of six milestones.'),link('#projects','See the milestones →'));
  portal.append(project);
}

function chapter(id) { return secs[idxOf(id)]; }
function choices(rows) {
  const box = el('div','choices');
  for (const [href,title,desc] of rows) {
    const a = link(href,'');
    a.append(el('strong',null,title),el('span',null,desc || 'Open →'));
    box.append(a);
  }
  portal.append(box);
}
function cases(id) {
  return [...chapter(id).querySelectorAll('h2')].filter(h=>/^(Case|Challenge|Decision) \d+\b/.test(h.textContent))
    .map(h=>['#'+id+'/'+slugify(h.textContent),h.textContent]);
}
function interview() {
  const bank = [];
  for (const strong of chapter('ch40').querySelectorAll('p > strong:first-child')) {
    const match = strong.textContent.match(/^(L\d\.\d+|[A-Z]\d{1,2}) \[(Senior|Architect|Principal)\] (?:\[[^\]]+\] )?(.*)/s);
    const answer = strong.parentElement.nextElementSibling;
    if (match && answer?.matches('details')) bank.push({id:match[1],level:match[2],prompt:match[3],answer});
  }
  const box = el('section','feature');
  const controls = el('div','actions');
  const filter = el('select','btn-quiet');
  filter.setAttribute('aria-label','Interview level');
  ['All levels','Senior','Architect','Principal','Needs review'].forEach(label=>filter.add(new Option(label,label)));
  const again = el('button','btn-primary','Shuffle question');
  const card = el('div');
  card.setAttribute('aria-live','polite');
  controls.append(filter,again);
  box.append(controls,card);
  const review = loadSet('reviewQuestions');
  const confident = loadSet('confidentQuestions');
  let current;
  function draw() {
    const pool = bank.filter(q=>!filter.selectedIndex || (filter.value==='Needs review' ? review.has(q.id) : q.level===filter.value));
    card.replaceChildren();
    if (!pool.length) {
      card.append(el('p',null,'No questions marked for review. Choose another level to practise.'));
      return;
    }
    const available = pool.length>1 ? pool.filter(q=>q!==current) : pool;
    current = available[Math.floor(Math.random()*available.length)];
    const answer = current.answer.cloneNode(true);
    answer.open = false;
    answer.querySelector('summary').textContent = 'Reveal model answer';
    const status = el('p');
    const buttons = el('div','actions');
    function report() {
      status.textContent = confident.size+' confident · '+review.size+' to review · '+bank.length+' total. Saved in this browser.';
      [...buttons.children].forEach((b,i)=>b.setAttribute('aria-pressed',String((i?review:confident).has(current.id))));
    }
    [confident,review].forEach((set,i)=>{
      const b = el('button','btn-quiet',i?'Needs review':'Confident');
      b.onclick = () => {
        const was = set.has(current.id);
        confident.delete(current.id); review.delete(current.id);
        if (!was) set.add(current.id);
        localStorage.setItem('reviewQuestions',JSON.stringify([...review]));
        localStorage.setItem('confidentQuestions',JSON.stringify([...confident]));
        report();
      };
      buttons.append(b);
    });
    report();
    card.append(el('small',null,current.level+' / '+current.id),el('h2',null,current.prompt),answer,buttons,status);
  }
  filter.onchange = again.onclick = draw;
  draw();
  portal.append(box);
  choices([[ragUrl(23),'RAG interview practice','Debugging scenarios ↗'],['#plan','30-day interview plan'],['#design','System design cases'],['#challenges','Architecture challenges']]);
  addPractice(portal,catalog.filter(m=>readySet.has(m.id)).length,catalog);
}
function plan() {
  const tasks = [
    ['ch40/the-system-design-framework','Rehearse the design framework'],['ch01','Explain when a workflow is enough'],
    ['ch03','Compare two agent patterns'],['ch04','Sketch the execution graph'],['ch08','Set a context budget'],
    ['ch11','Defend a retrieval strategy'],['ch12','Design a router'],['ch13','Write a tool contract'],
    ['ch14','Draw the authorization boundary'],['ch16','Trace a failed request'],
    ...cases('ch41').map(([url,title])=>[url.slice(1),title]),
    ...cases('ch42').map(([url,title])=>[url.slice(1),title]),
    ['ch40/timed-round','Run a timed mock interview']
  ];
  const done = loadSet('interviewDays');
  const list = el('div','schedule');
  tasks.forEach(([url,title],i)=>{
    const row = el('div');
    const check = el('input');
    check.type='checkbox'; check.checked=done.has(url);
    check.setAttribute('aria-label','Day '+(i+1)+' completed');
    check.onchange = () => {
      if (check.checked) done.add(url); else done.delete(url);
      localStorage.setItem('interviewDays', JSON.stringify([...done]));
    };
    row.append(check,link('#'+url,'Day '+(i+1)+' · '+title));
    list.append(row);
  });
  portal.append(list);
}
function resources() {
  choices([['#rag','The RAG Architect’s Handbook'],['#diagrams','Architecture library'],['#plan','30-day interview plan'],['#labs','Hands-on labs'],['#ch22','Quick-recall answers'],['#whats-new','What’s new']]);
  portal.append(el('h2',null,'Chapter cheat sheets'));
  for (const m of catalog) {
    const takeaway = chapter(m.id).querySelector('.section-interview .section-card-body');
    if (!takeaway) continue;
    const d = el('details','recap');
    d.append(el('summary',null,m.label+' · '+m.title),takeaway.cloneNode(true),link('#'+m.id,'Read chapter →'));
    portal.append(d);
  }
}
function labs() {
  choices(['agent-routing','dispute-workflow','green-spans'].map(name=>[
    DASH.build.url.replace('/tree/','/blob/').replace('/bank-agent','/labs/')+name+'.py',name+'.py','View on GitHub ↗']));
  portal.append(el('h2',null,'Chapter exercises'));
  choices(catalog.flatMap(m=>{
    const exercises = [...chapter(m.id).querySelectorAll('.section-lab .section-card-title')];
    return exercises.map(lab=>['#'+m.id+'/'+slugify(lab.textContent),m.label+' · '+m.title,
      (labSet.has(m.id)?'Chapter lab done ✓ · ':'') + lab.textContent+' →']);
  }));
}
function route() {
  const key = location.hash.slice(1).split('/')[0] || 'home';
  if (key !== 'home' && (key === 'overview' || !Object.hasOwn(destinations,key))) {
    show(fromHash(),false);
    jumpTo(hashFragment());
    return;
  }
  closeMenu();
  closeTocPop();
  tocState = null;
  document.body.classList.add('in-portal');
  document.body.classList.remove('is-home');
  document.getElementById('sidebar').classList.remove('open');
  markNav(({plan:'interview',diagrams:'resources',design:'interview',challenges:'interview',labs:'projects'})[key] || key);
  portal.hidden = false;
  portal.replaceChildren();
  document.title = 'Enterprise AI Architect';
  if (key === 'home') renderHome();
  else {
    const [title,desc] = destinations[key];
    document.title = title+' · '+document.title;
    portal.append(link('#home','← Home'),el('h1',null,title),el('p','lead',desc));
    switch (key) {
      case 'rag': handbook(); break;
      case 'projects': addFlagship(portal); addPortfolio(portal); break;
      case 'interview': interview(); break;
      case 'design': choices(cases('ch41')); break;
      case 'challenges': choices(cases('ch42')); break;
      case 'resources': resources(); break;
      case 'plan': plan(); break;
      case 'labs': labs(); break;
      case 'diagrams':
        choices(META.flatMap((m,i)=>[...secs[i].querySelectorAll('.svg-figure')].map((fig,j)=>
          ['#'+m.id+'/visual-'+j,fig.querySelector('title')?.textContent || m.title,m.label+' →'])));
        break;
    }
  }
  const footer = el('footer');
  footer.append(link('#home','Enterprise AI Architect'),link('https://medium.com/@jangidajay271','By Ajay Jangid ↗'),link('#whats-new','What’s new'));
  portal.append(footer);
  window.scrollTo(0,0);
}
