// Shared catalog and topic reader. The enterprise course keeps its existing reader.
function saveReaderValue(key,value) {
  try { localStorage.setItem(key,value); }
  catch (error) {
    console.warn('Could not persist course progress',error);
    if (!coursePage.querySelector('[data-save-warning]')) {
      const warning=el('p',null,'Browser storage is unavailable. Changes may be lost when you leave this page.');
      warning.dataset.saveWarning='';
      warning.setAttribute('role','alert');
      coursePage.prepend(warning);
    }
  }
}
const courseFilters = new Map();
const topicIndex = COURSES.flatMap(course => (course.lessons || []).flatMap(lesson =>
  lesson.topics.map(topic => ({
    course, lesson, topic, url: '#' + course.id + '/' + lesson.id + '/' + topic.id,
    text: [lesson.module, lesson.title, topic.title, ...topic.tags].join(' ').toLowerCase()
  }))
));
function searchCourses(query) {
  const terms = query.toLowerCase().trim().split(/\s+/);
  return topicIndex.filter(item=>terms.every(term=>item.text.includes(term)))
    .sort((a,b)=>Number(b.topic.title.toLowerCase().includes(query))-Number(a.topic.title.toLowerCase().includes(query)));
}
function courseKey(course,field) { return 'learning:'+course.id+':'+field; }
function progressMeter(done,total,label) {
  const wrap = el('div','course-progress');
  const bar = el('progress');
  bar.max = total;
  bar.value = done;
  bar.setAttribute('aria-label',label+' completed');
  wrap.append(el('span',null,done+' of '+total+' '+label+' completed'),el('b',null,Math.round(done/total*100)+'%'),bar);
  return wrap;
}
function lastVisit(course) {
  if (course.reader==='enterprise') {
    const m = META[idxOf(localStorage.getItem('lastChapter'))];
    return m && {label:m.label,title:m.title,url:'#'+m.id};
  }
  const url = localStorage.getItem(courseKey(course,'last'));
  const item = topicIndex.find(t=>t.course===course && t.url===url);
  return item && {label:course.id.toUpperCase()+' · '+item.lesson.id,title:item.topic.title,url};
}
function recentCourse() {
  return lastVisit(COURSES.find(c=>c.id===localStorage.getItem('learning:lastCourse')) || COURSES[0]);
}
function courseStats(course) {
  if (course.reader==='enterprise') {
    return progressMeter(catalog.filter(m=>completedSet.has(m.id)).length,catalog.length,'chapters including the primer');
  }
  const done = loadSet(courseKey(course,'topics'));
  const all = topicIndex.filter(t=>t.course===course);
  return progressMeter(all.filter(t=>done.has(t.url)).length,all.length,'topics');
}
function renderCatalog() {
  const grid = el('div','course-grid');
  COURSES.forEach(course=>{
    const card = el('section','course-card');
    const route = '#'+(course.route || course.id);
    const last = lastVisit(course);
    const title = el('h2');
    title.append(link(route,course.title,'course-name'));
    const groups = course.lessons ? new Set(course.lessons.map(l=>l.module)).size : DASH.modules.length-1;
    const count = course.lessons ? course.lessons.length+' lessons' : (catalog.length-1)+' chapters + primer';
    card.append(el('small',null,count+' · '+groups+(groups===1?' module':' modules')),title,el('p',null,course.description));
    const tags = el('div','course-tags');
    course.highlights.forEach(label=>tags.append(el('span',null,label)));
    const actions = el('div','actions');
    actions.append(link(route,'View course →','btn-primary'));
    if (last) actions.append(link(last.url,'Resume '+last.label,'btn-quiet'));
    card.append(tags,courseStats(course),actions);
    grid.append(card);
  });
  portal.append(grid);
}
function connectCourses() {
  COURSES.forEach(course=>{
    for (const [chapterId,ids] of Object.entries(course.connections || {})) {
      const glance = chapter(chapterId).querySelector('.glance-links');
      if (!glance) continue;
      const row = el('aside','related-course');
      row.append(link('#'+course.id,course.title+' →'));
      ids.forEach(id=>{
        const lesson = course.lessons.find(l=>l.id===id);
        row.append(link('#'+course.id+'/'+id,id+' · '+lesson.title));
      });
      glance.after(row);
    }
  });
}
function courseHome(course) {
  const base = '#'+course.id;
  const all = topicIndex.filter(t=>t.course===course);
  const done = loadSet(courseKey(course,'topics'));
  const last = lastVisit(course);
  const first = all.find(t=>!done.has(t.url));
  const intro = el('section','course-intro');
  const copy = el('div');
  copy.append(link('#courses','← All courses'),el('h1',null,course.title),el('p',null,course.description));
  const status = el('div','course-status');
  const finished = course.lessons.filter(l=>l.topics.every(t=>done.has(base+'/'+l.id+'/'+t.id))).length;
  status.append(el('small',null,finished+' / '+course.lessons.length+' lessons complete'),courseStats(course));
  const actions = el('div','actions');
  const resume = last && !done.has(last.url) ? last.url : first?.url;
  actions.append(link(resume || all[0].url,!resume?'Review course':last?'Continue →':'Start learning →','btn-primary'));
  if (course.source) actions.append(link(course.source,'Original reader ↗'));
  if(course.id==='system')actions.append(link('#system/5/learn','Guided voice case →'),link('#design','Mock interviews'));
  status.append(actions);
  intro.append(copy,status);
  coursePage.append(intro);
  const modules = [...new Set(course.lessons.map(l=>l.module))];
  const filter = el('div','course-filter');
  const query = el('input');
  query.type='search';
  query.placeholder='Find a lesson or topic…';
  query.setAttribute('aria-label','Search lesson and topic titles');
  const select = el('select');
  select.setAttribute('aria-label','Filter by module');
  select.add(new Option('All modules',''));
  modules.forEach(m=>select.add(new Option(m,m)));
  const tags = el('div','course-tabs');
  const list = el('div','lesson-groups');
  const total = el('span','result-count');
  total.setAttribute('aria-live','polite');
  const saved = courseFilters.get(course.id);
  let mode = saved?.mode || 'All';
  query.value = saved?.query || '';
  select.value = saved?.module || '';
  function refresh() {
    courseFilters.set(course.id,{mode,query:query.value,module:select.value});
    const q = query.value.trim().toLowerCase();
    const results = all.filter(t=>(!select.value || select.value===t.lesson.module) &&
      (mode==='All' || (mode==='Unfinished' ? !done.has(t.url) : t.topic.tags.includes(mode))) &&
      q.split(/\s+/).every(word=>t.text.includes(word)));
    for (const b of tags.children) b.setAttribute('aria-pressed',String(b.textContent===mode));
    total.textContent=results.length+' of '+all.length+' topics';
    list.replaceChildren();
    if (!results.length) list.append(el('p',null,'No matching topics. Try another keyword or clear the filters.'));
    modules.forEach((module,index)=>{
      const items = results.filter(t=>t.lesson.module===module);
      if (!items.length) return;
      const heading = el('h2');
      heading.append(el('span',null,String(index+1).padStart(2,'0')),module.replace(/^Part [IVX]+ — /,''));
      const grid = el('div','lesson-grid');
      course.lessons.filter(l=>l.module===module).forEach(lesson=>{
        const hits = items.filter(t=>t.lesson===lesson);
        if (!hits.length) return;
        const card = el('section','lesson-card');
        const progress = lesson.topics.filter(t=>done.has(base+'/'+lesson.id+'/'+t.id)).length;
        const name = el('h3');
        name.append(link(hits[0].url,lesson.title,'course-name'));
        const meta = el('small',null,(course.id==='governance'?'Chapter ':'Lesson ')+lesson.id+' · '+progress+'/'+lesson.topics.length+' done'+(progress===lesson.topics.length?' ✓':''));
        const links = el('details');
        links.open = Boolean(q || mode!=='All' || select.value);
        links.append(el('summary',null,'Browse '+hits.length+(hits.length===1?' topic':' topics')));
        hits.forEach(t=>links.append(link(t.url,(done.has(t.url)?'✓ ':'')+t.topic.title,'topic-link')));
        const labels = el('div','course-tags');
        const features = new Set(hits.flatMap(t=>t.topic.tags));
        features.forEach(tag=>labels.append(link(hits.find(t=>t.topic.tags.includes(tag)).url,tag,'feature-link')));
        card.append(meta,name,labels,links);
        grid.append(card);
      });
      list.append(heading,grid);
    });
  }
  ['All','Unfinished',...new Set(all.flatMap(t=>t.topic.tags))].forEach(tag=>{
    const b = el('button',null,tag);
    b.onclick = ()=>{mode=tag;refresh();};
    tags.append(b);
  });
  const clear = el('button','btn-quiet','Reset filters');
  clear.onclick = ()=>{query.value='';select.value='';mode='All';refresh();};
  query.oninput=select.onchange=refresh;
  filter.append(query,select,clear);
  coursePage.append(filter,tags,total,list);
  refresh();
}
function prepareTopic(article) {
  article.querySelectorAll('.decision-map').forEach(figure=>{
    const tabs=figure.querySelectorAll('.trace-tabs button');
    const panels=figure.querySelectorAll('.trace-readout > div');
    tabs.forEach((tab,index)=>{
      tab.onclick=()=>{
        tabs.forEach((button,i)=>button.setAttribute('aria-pressed',String(index===i)));
        panels.forEach((panel,i)=>{panel.hidden=i!==index;});
      };
    });
  });
  // Interview practice is a list of disclosures, separate from Agentic takeaway banners.
  article.querySelectorAll('.section-interview').forEach(section=>{
    section.classList.replace('section-interview','interview-practice');
    let number = 0;
    section.querySelectorAll('.section-card-body > p').forEach(p=>{
      const q = p.querySelector('strong:first-child');
      if (!q) return;
      if (q.textContent.startsWith('Spoken compression:')) {
        p.classList.add('practice-takeaway');
        q.textContent = 'In a nutshell';
        return;
      }
      if (!q.textContent.startsWith('Q:')) return;
      const reveal = el('details','practice-question');
      const summary = el('summary');
      summary.append(el('span','question-number','Q'+(++number)),
        el('span',null,q.textContent.slice(2).trim()));
      q.remove();
      p.querySelectorAll(':scope > em').forEach(label=>{
        if (/^(Tests|Answer core|Fails when):$/.test(label.textContent.trim())) {
          label.classList.add('answer-label');
        }
      });
      p.replaceWith(reveal);
      reveal.append(summary,p);
    });
  });
  article.querySelectorAll('pre > code').forEach(code=>{
    const copy = el('button','mini','Copy code');
    copy.onclick = async ()=>{
      try { await navigator.clipboard.writeText(code.textContent); copy.textContent='Copied'; }
      catch { copy.textContent='Select code to copy'; }
    };
    code.parentNode.before(copy);
  });
  renderDiagrams(article);
}
// The shared shell owns the sidebar, reading column, outline and bottom bar.
// Course-specific content lives in slots so the original chapter DOM stays intact.
const coursePage = document.getElementById('coursePage');
const courseNav = document.getElementById('courseNav');
const openGroups = new Map();
let topicNavigation = null;

function leaveCourse() {
  if (!topicNavigation) return;
  topicNavigation = null;
  coursePage.replaceChildren();
  courseNav.replaceChildren();
  document.body.classList.remove('topic-reader');
  tocBtn.textContent = 'On this page';
  toc.setAttribute('aria-label','On this page');
  tocPop.setAttribute('aria-label','On this page');
}
function stepReader(delta) {
  if (!topicNavigation) return show(cur+delta);
  const url = delta<0 ? topicNavigation.prev : topicNavigation.next;
  if (url) location.hash=url;
}
function courseSidebar(course,item,done,all) {
  const base='#'+course.id;
  const stats=el('div','progress-card');
  const title=el('div','progress-card-title');
  const pct=el('span');
  title.append(el('span',null,'Curriculum Progress'),pct);
  const track=el('div','progress-meter');
  const fill=el('div','progress-meter-fill');
  track.append(fill);
  const sub=el('div','progress-sub');
  stats.append(title,track,sub);
  const home=link(base,'Overview','nav-link'+(item?'':' active'));
  courseNav.replaceChildren(stats,home);
  courseNav.onclick=e=>{
    if (e.target.closest('a')) document.getElementById('sidebar').classList.remove('open');
  };
  const opened=openGroups.get(course.id) || new Set();
  openGroups.set(course.id,opened);
  const counters=[];
  let active=home;
  for (const module of new Set(course.lessons.map(l=>l.module))) {
    const lessons=course.lessons.filter(l=>l.module===module);
    const group=el('div','module-group');
    const heading=el('button','module-header');
    const count=el('span','module-count');
    heading.append(el('span','module-name',module),count);
    const list=el('div','module-list');
    function expand(on) {
      group.classList.toggle('open',on);
      heading.setAttribute('aria-expanded',String(on));
    }
    expand(opened.has(module) || module===item?.lesson.module || (!item && lessons[0]===course.lessons[0]));
    heading.onclick=()=>{
      const on=heading.getAttribute('aria-expanded')!=='true';
      if(on) opened.add(module); else opened.delete(module);
      expand(on);
    };
    const entries=lessons.map(lesson=>{
      const current=lesson===item?.lesson;
      const a=link(base+'/'+lesson.id,'','nav-link'+(current?' active':''));
      if(current) {active=a; a.setAttribute('aria-current','page');}
      const check=el('span','nav-checkbox');
      a.append(check,el('span',null,lesson.id+' · '+lesson.title));
      list.append(a);
      return {check,lesson};
    });
    counters.push(()=>{
      let n=0;
      entries.forEach(({check,lesson})=>{
        const complete=lesson.topics.every(t=>done.has(base+'/'+lesson.id+'/'+t.id));
        check.classList.toggle('checked',complete);
        check.textContent=complete?'✓':'';
        if(complete) n++;
      });
      count.textContent=n+'/'+lessons.length;
    });
    group.append(heading,list);
    courseNav.append(group);
  }
  const sidebar=document.getElementById('sidebar');
  sidebar.scrollTop=Math.max(0,active.offsetTop-sidebar.clientHeight/2);
  return ()=>{
    const n=all.filter(t=>done.has(t.url)).length;
    pct.textContent=Math.round(n/all.length*100)+'%';
    fill.style.width=pct.textContent;
    sub.textContent=n+' of '+all.length+' topics completed';
    counters.forEach(refresh=>refresh());
  };
}
function renderCourse(course,[lessonId,topicId]) {
  const all=topicIndex.filter(t=>t.course===course);
  const item=all.find(t=>String(t.lesson.id)===lessonId && (!topicId || t.topic.id===topicId));
  const pos=all.indexOf(item);
  const base='#'+course.id;
  const key=courseKey(course,'topics');
  const done=loadSet(key);
  const next=all[pos+1];
  topicNavigation={prev:item ? (all[pos-1]?.url || base) : null,next:next?.url};
  portal.hidden=true;
  portal.replaceChildren();
  document.body.classList.remove('in-portal');
  document.body.classList.add('topic-reader');
  document.body.classList.toggle('is-home',!item);
  document.body.classList.toggle('has-toc',!!item);
  toc.hidden=!item;
  toc.replaceChildren();
  tocPop.replaceChildren();
  tocBtn.textContent='In this lesson';
  toc.setAttribute('aria-label','In this lesson');
  tocPop.setAttribute('aria-label','In this lesson');
  document.getElementById('prevBtn').disabled=!topicNavigation.prev;
  document.getElementById('nextBtn').disabled=!topicNavigation.next;
  document.getElementById('posIndicator').textContent=item?'Lesson '+item.lesson.id:'Overview';
  document.title=course.title+' · Enterprise AI Architect';
  const refreshSidebar=courseSidebar(course,item,done,all);
  if (!item) {refreshSidebar();courseHome(course);return;}
  const {lesson,topic,url}=item;
  const topics=all.filter(t=>t.lesson===lesson);
  document.title=topic.title+' · '+course.title;
  const body=el('section','chapter topic-main');
  const article=el('article','topic-article');
  const complete=el('button','meta-toggle');
  const advance=el('button','btn-primary up-next-btn');
  const controls=el('div','chapter-meta-bar');
  const status=el('span','crumb-pos');
  controls.append(link(base,'← Course overview'),status,complete);
  const crumb=el('div','chapter-crumb');
  crumb.append(el('span','crumb-module',lesson.module),el('span','crumb-pos',(course.id==='governance'?'Chapter ':'Lesson ')+lesson.id+' · '+lesson.title));
  const segments=el('div','mod-segs');
  const head=el('div','chapter-head');
  head.append(crumb,segments);
  const up=el('div','up-next');
  const info=el('div');
  info.append(el('div','up-next-label',next?'Up next':'End of course'),el('div','up-next-title',next?.topic.title || 'Course overview'));
  if(next && next.lesson!==lesson) info.append(el('div','up-next-module',next.lesson.title));
  up.append(info,advance);
  complete.disabled=advance.disabled=true;
  function update() {
    refreshSidebar();
    status.textContent=topics.filter(t=>done.has(t.url)).length+' of '+topics.length+' topics completed';
    segments.replaceChildren();
    toc.replaceChildren(el('div','toc-title','In this lesson'));
    tocPop.replaceChildren();
    topics.forEach(t=>{
      const selected=t===item;
      const seg=link(t.url,'','mod-seg'+(done.has(t.url)?' done':'')+(selected?' current':''));
      seg.title=t.topic.title;
      seg.setAttribute('aria-label',t.topic.title);
      segments.append(seg);
      for (const target of [toc,tocPop]) {
        const a=link(t.url,(done.has(t.url)?'✓ ':'')+t.topic.title,selected?'active':'');
        if (selected) a.setAttribute('aria-current','page');
        a.onclick=()=>{closeTocPop(); if(selected) window.scrollTo(0,0);};
        target.append(a);
      }
    });
    complete.textContent=done.has(url)?'Completed ✓ · Undo':'Mark complete';
    complete.classList.toggle('on',done.has(url));
    complete.setAttribute('aria-pressed',String(done.has(url)));
    advance.textContent=next?(done.has(url)?'Continue →':'Complete and continue →'):'Finish and view progress';
  }
  let syncSteps;
  function save(value, fromStep=false) {
    if (!fromStep) syncSteps?.(value);
    if (value) done.add(url); else done.delete(url);
    saveReaderValue(key,JSON.stringify([...done]));
    update();
  }
  complete.onclick=()=>save(!done.has(url));
  advance.onclick=()=>{save(true);location.hash=next?.url || base;};
  update();
  body.append(head);
  if(course.id==='system' && lesson.id>0){
    const modes=el('nav','design-modes');
    modes.setAttribute('aria-label','Design mode');
    for(const [id,label] of [['learn','Learn Design'],['practice','Knowledge Check'],['brief','Mock Interview']]){
      const a=link('#system/'+lesson.id+'/'+id,label);
      if(topic.id===id)a.setAttribute('aria-current','page');
      modes.append(a);
    }
    body.append(modes);
  }
  body.append(el('h1',null,topic.title),article);
  const related=Object.entries(course.connections || {}).filter(([,ids])=>ids.includes(lesson.id));
  if (related.length) {
    const links=el('aside','related-course');
    links.append(el('strong',null,'Apply in Agentic AI'));
    related.forEach(([id])=>links.append(link('#'+id,META[idxOf(id)].title)));
    body.append(links);
  }
  body.append(up);
  coursePage.append(controls,body);
  article.textContent='Loading topic…';
  Promise.resolve(embeddedCourses[course.id]).then(lessons=>{
    if (!body.isConnected) return;
    const selected=lessons.find(l=>l.id===lesson.id)?.topics.find(t=>t.id===topic.id);
    if (!selected) throw new Error('Topic unavailable');
    article.innerHTML=selected.body;
    enhanceTopicFlows(article,item);
    prepareTopic(article);
    mountRound(article);
    if(course.id==='system')syncSteps=mountDesign(article,url,done.has(url),value=>save(value,true));
    complete.disabled=advance.disabled=false;
    saveReaderValue(courseKey(course,'last'),url);
    saveReaderValue('learning:lastCourse',course.id);
  }).catch(error=>{
    if (!body.isConnected) return;
    console.error('Could not initialize topic',url,error);
    if (article.querySelector('[data-guide]')) {
      article.prepend(el('p',null,'Some interactive features could not start. You can still read the steps below.'));
      return;
    }
    const retry=el('button','btn-quiet','Retry');
    retry.onclick=route;
    article.replaceChildren(el('p',null,'Unable to load this topic. For offline reading, open Agentic-AI-Reader.html.'),retry);
    if (course.source && lesson.id <= (course.sourceLessons ?? Infinity)) article.append(link(course.source+'#ch'+String(lesson.id).padStart(2,'0'),' Open original lesson ↗'));
  });
}

function mountDesign(article,url,completed,save) {
  const quiz=article.querySelector('.case-check');
  if(quiz){
    const answers=quiz.querySelectorAll('button');
    answers.forEach(button=>button.onclick=()=>{
      answers.forEach(option=>option.setAttribute('aria-pressed',String(option===button)));
      quiz.querySelector('[role=status]').textContent=button.dataset.correct==='True'
        ? 'Correct. Here’s why.' : 'That choice misses a constraint. Here’s why.';
      quiz.querySelector('details').open=true;
    });
  }
  const guide=article.querySelector('[data-guide]');
  if(!guide)return;
  const stages=[...guide.querySelectorAll('[data-stage]')];
  const stored=loadSet(url+':steps');
  function refresh(){
    const checked=stages.filter(s=>s.checked).map(s=>s.dataset.stage);
    guide.firstElementChild.textContent=checked.length+' / '+stages.length+' steps explained';
    saveReaderValue(url+':steps',JSON.stringify(checked));
    return checked.length===stages.length;
  }
  stages.forEach((s,i)=>{
    s.checked=completed||stored.has(s.dataset.stage);
    s.onchange=()=>{
      save(refresh());
      if(s.checked && stages[i+1])stages[i+1].closest('details').open=true;
    };
  });
  (stages.find(s=>!s.checked)||stages[0]).closest('details').open=true;
  refresh();
  const versions=guide.querySelector('[data-evolution]');
  const layers=versions.querySelectorAll('li');
  const buttons=versions.querySelectorAll('button');
  const nodes=versions.querySelectorAll('.version-map span');
  function chooseVersion(i){
    nodes.forEach((node,j)=>{
      node.hidden=j>i;
      node.classList.toggle('added',j===i);
    });
    buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
    layers.forEach((layer,j)=>layer.hidden=j>i);
  }
  buttons.forEach((button,i)=>button.onclick=()=>chooseVersion(i));
  chooseVersion(0);
  const pool=guide.querySelector('[data-sizing]');
  const fields=[...pool.querySelectorAll('input')];
  const result=pool.querySelector('output');
  pool.oninput=()=>{
    if(fields.some(f=>!f.validity.valid)){
      result.textContent='Use positive capacity and demand, 0–100% utilization above zero, whole nonnegative spares and nonnegative cost.';
      return;
    }
    const [demand,rate,target,spare,cost,hours]=fields.map(f=>f.valueAsNumber);
    const usable=rate*target/100;
    const active=Math.ceil(demand/usable);
    result.textContent=usable.toLocaleString()+' usable per worker · '+active+' active + '+spare+' spare = '+(active+spare)+' total · '+((active+spare)*hours*cost).toLocaleString()+' cost units';
  };
  pool.oninput();
  return value=>{stages.forEach(s=>s.checked=value);refresh();};
}
