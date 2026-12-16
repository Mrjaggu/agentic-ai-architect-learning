// Hash routes share the reader's chapter data, progress and search.
const portal = document.getElementById('portal');
const menu = document.getElementById('menuToggle');
const nav = document.getElementById('siteNav');
const catalog = META.filter(m => m.id.startsWith('ch'));
const destinations = {
  technical: ['Deep technical round','Explain your approach aloud. Reveal the next constraint before comparing your answer.'],
  board: ['Architecture review board','Choose a scenario. Defend the revised design in 15 minutes and record your score.'],
  readiness: ['Interview readiness','Self-assessments saved on this device. The breakdown averages your last five scored rounds.'],
  calculators: ['Capacity calculators','Change any assumption to recalculate. All defaults are illustrative.'],
  failures: ['Production failure labs','Choose the next action, then check what evidence would prove recovery.'],
  tracker: ['Regulatory and research tracker','Editorial review · 16 December 2026. This is a dated reading list. Confirm current applicability against the original sources before a deployment.'],
  courses: ['Courses', 'Choose a course or pick up where you left off. Progress is saved in this browser.', 'M3 5Q8 3 12 6Q16 3 21 5V19Q16 17 12 20Q8 17 3 19ZM12 6V20'],
  interview: ['Interview prep', 'Practise by level, reveal model answers and revisit difficult questions.', 'M3 4H21V17H10L5 21V17H3ZM7 9H17M7 13H13'],
  projects: ['Projects', 'Build a banking agent in six milestones or choose a portfolio project.', 'M3 6H10L12 8H21V20H3ZM9 12L7 14L9 16M15 12L17 14L15 16'],
  design: ['System design', 'Practise 30 cases across five domains. Compare your solution and defend a change of constraints.', 'M9 3H15V9H9ZM12 9V13M5 16V13H19V16M2 16H8V21H2ZM16 16H22V21H16Z'],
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
function renderHome() {
  const last = recentCourse();
  const hero = el('section','welcome');
  const intro = el('div');
  intro.append(el('small',null,'Enterprise AI architecture'), el('h1',null,'Design, build and defend AI systems.'));
  intro.append(el('p',null,'Build agents and retrieval systems, size inference infrastructure and govern financial workflows. Test your decisions in 30 design interviews.'));
  const actions = el('div','actions');
  actions.append(link(last ? last.url : '#courses',last ? 'Resume '+last.label+' →' : 'Browse courses →','btn-primary'),link('#projects','Explore projects','btn-quiet'),link('#interview','Interview prep','btn-quiet'));
  intro.append(actions);
  if (last) intro.append(el('p','resume',last.title));
  hero.append(intro);
  hero.insertAdjacentHTML('beforeend',stackArt());
  const counts = el('div','counts');
  [[COURSES.length,'courses'],[catalog.length+COURSES.reduce((n,c)=>n+(c.lessons?.length||0),0),'chapters and lessons'],[DASH.interview.questions,'interview questions'],[DASH.projects.length,'portfolio projects']].forEach(([n,t])=>{
    const stat = el('div'); stat.append(el('strong',null,n), t); counts.append(stat);
  });
  portal.append(hero,counts,el('h2',null,'What would you like to do today?'),tiles(['courses','interview','projects','design','labs','challenges']));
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
  choices([['#ch22','Quick revision','Short answers by chapter'],['#technical','Deep technical round','Progressive follow-ups and reference answers'],['#design','System design round','30 timed case studies'],['#board','Architecture review board','Defend a change in constraints'],['#readiness','Readiness dashboard','Scores and gaps'],['#plan','30-day interview plan','Choose a practice track']]);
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
  choices([...COURSES.flatMap(c=>c.practice ? [['#'+c.id+'/'+c.practice.lesson,c.practice.title,c.practice.label+' →']] : []),['#design','System design cases'],['#challenges','Architecture challenges']]);
  addPractice(portal,catalog.filter(m=>readySet.has(m.id)).length,catalog);
}
function plan() {
  const tasks = [
    ['ch40/the-system-design-framework','Rehearse the design framework'],['ch01','Explain when a workflow is enough'],
    ['ch03','Compare two agent patterns'],['ch04','Sketch the execution graph'],['ch08','Set a context budget'],
    ['ch11','Defend a retrieval strategy'],['ch12','Design a router'],['ch13','Write a tool contract'],
    ['ch14','Draw the authorization boundary'],['ch16','Trace a failed request'],
    ...cases('ch41').slice(0,8).map(([url,title])=>[url.slice(1),title]),
    ...cases('ch42').slice(0,11).map(([url,title])=>[url.slice(1),title]),
    ['ch40/timed-round','Run a timed mock interview']
  ];
  const track=el('select','plan-track');
  track.setAttribute('aria-label','30-day track');
  ['Original plan','Banking and governance','Platform engineering','30 design interviews'].forEach(t=>track.add(new Option(t,t)));
  track.value=localStorage.getItem('practice:plan')||'Original plan';
  track.onchange=()=>{localStorage.setItem('practice:plan',track.value);route();};
  portal.append(track);
  const library=COURSES.find(c=>c.id==='system').lessons.filter(l=>l.id>0);
  const pick=ids=>ids.map(id=>['system/'+id+'/brief',library.find(c=>c.id===id).title]);
  if(track.selectedIndex===3) tasks.splice(0,tasks.length,...pick(library.map(c=>c.id).slice(0,30)));
  else if(track.selectedIndex>0){
    const bank=track.selectedIndex===1;
    const extra=COURSES.find(c=>c.id===(bank?'governance':'inference')).lessons;
    const practice=extra.flatMap(l=>l.topics.map(t=>[(bank?'governance':'inference')+'/'+l.id+'/'+t.id,t.title]));
    tasks.splice(10,19,...pick(bank?[1,2,3,4,5,6,7,8]:[16,17,19,26,27,28,29,30]),...practice.filter((_,i)=>i%2===0 || i===practice.length-1 || !bank).slice(0,11));
  }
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
  choices([['#calculators','Capacity calculators'],['#tracker','Regulatory and research tracker'],['#failures','Production failure labs'],['#readiness','Readiness dashboard']]);
  choices([['#courses','Browse courses'],['#diagrams','Architecture library'],['#plan','30-day interview plan'],['#labs','Hands-on labs'],['#ch22','Quick-recall answers'],['#whats-new','What’s new']]);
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
  choices([["#failures","Production failure labs"],["#calculators","Capacity calculators"]]);
  choices(['agent-routing','dispute-workflow','green-spans','rag-platform','approval-gate','design-examples'].map(name=>[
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
  const course = COURSES.find(c=>c.lessons && c.id===key);
  if (!course && key !== 'home' && !Object.hasOwn(destinations,key)) {
    show(fromHash(),false);
    jumpTo(hashFragment());
    return;
  }
  closeMenu();
  closeTocPop();
  tocState = null;
  leaveCourse();
  document.body.classList.add('in-portal');
  document.body.classList.remove('is-home');
  document.getElementById('sidebar').classList.remove('open');
  markNav(course ? 'courses' : ({technical:'interview',board:'interview',readiness:'interview',tracker:'resources',calculators:'resources',failures:'projects',plan:'interview',diagrams:'resources',design:'interview',challenges:'interview',labs:'projects'})[key] || key);
  portal.hidden = false;
  portal.replaceChildren();
  document.title = 'Enterprise AI Architect';
  if (course) {
    renderCourse(course,location.hash.slice(1).split('/').slice(1));
    window.scrollTo(0,0);
    return;
  }
  else if (key === 'home') renderHome();
  else {
    const [title,desc] = destinations[key];
    document.title = title+' · '+document.title;
    portal.append(link('#home','← Home'),el('h1',null,title),el('p','lead',desc));
    switch (key) {
      case 'courses': renderCatalog(); break;
      case 'projects': addFlagship(portal); addPortfolio(portal); break;
      case 'interview': interview(); break;
      case 'design': designLibrary(); break;
      case 'technical': technicalRound(); break;
      case 'board': boardLibrary(); break;
      case 'readiness': readiness(); break;
      case 'calculators': calculators(); break;
      case 'tracker': sourceTracker(); break;
      case 'failures': failureDrills(); break;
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
