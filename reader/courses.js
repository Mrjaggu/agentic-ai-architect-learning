// Shared catalog and topic reader. The enterprise course keeps its existing reader.
const courseCache = new Map();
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
    card.append(el('small',null,count+' · '+groups+' modules'),title,el('p',null,course.description));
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
  status.append(actions);
  intro.append(copy,status);
  portal.append(intro);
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
        const meta = el('small',null,'Lesson '+lesson.id+' · '+progress+'/'+lesson.topics.length+' done'+(progress===lesson.topics.length?' ✓':''));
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
  portal.append(filter,tags,total,list);
  refresh();
}
function loadCourse(course) {
  if (embeddedCourses[course.id]) return Promise.resolve(embeddedCourses[course.id]);
  if (!courseCache.has(course.id)) {
    const request = fetch('reader/content/'+course.id+'.json').then(response=>{
      if (!response.ok) throw new Error('Course unavailable');
      return response.json();
    }).catch(error=>{courseCache.delete(course.id);throw error;});
    courseCache.set(course.id,request);
  }
  return courseCache.get(course.id);
}
function prepareTopic(article) {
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
function renderCourse(course,[lessonId,topicId]) {
  const all = topicIndex.filter(t=>t.course===course);
  const item = all.find(t=>String(t.lesson.id)===lessonId && (!topicId || t.topic.id===topicId));
  document.title=course.title+' · Enterprise AI Architect';
  if (!item) {courseHome(course);return;}
  const {lesson,topic,url}=item;
  const pos=all.indexOf(item);
  const base='#'+course.id;
  document.title=topic.title+' · '+course.title;
  const key=courseKey(course,'topics');
  const done=loadSet(key);
  const layout=el('div','topic-layout');
  const side=el('aside','topic-side');
  const body=el('div','topic-main');
  const article=el('article','chapter topic-article');
  const contents=el('details','lesson-outline');
  contents.open=!window.matchMedia('(max-width: 800px)').matches;
  const select=el('select');
  select.setAttribute('aria-label','Jump to lesson');
  course.lessons.forEach(l=>select.add(new Option(l.id+' · '+l.title,l.id)));
  select.value=String(lesson.id);
  select.onchange=()=>{location.hash=base+'/'+select.value;};
  const meter=el('div');
  side.append(link(base,'← Course overview'),meter,select,contents);
  const complete=el('button','btn-quiet');
  const next=all[pos+1];
  const advance=el('button','btn-primary',next?'Complete and continue →':'Complete course topic');
  const controls=el('div','actions');
  controls.append(complete,advance);
  complete.disabled=advance.disabled=true;
  function update() {
    const topics=all.filter(t=>t.lesson===lesson);
    meter.replaceChildren(progressMeter(topics.filter(t=>done.has(t.url)).length,topics.length,'topics in this lesson'));
    contents.replaceChildren(el('summary',null,'In this lesson'));
    topics.forEach(t=>{
      const a=link(t.url,(done.has(t.url)?'✓ ':'')+t.topic.title,'topic-link');
      if (t===item) a.setAttribute('aria-current','page');
      contents.append(a);
    });
    complete.textContent=done.has(url)?'Completed ✓ · Undo':'Mark complete';
    complete.setAttribute('aria-pressed',String(done.has(url)));
    advance.textContent=next?(done.has(url)?'Continue →':'Complete and continue →'):'Finish and view progress';
  }
  function save(value) {
    if (value) done.add(url); else done.delete(url);
    localStorage.setItem(key,JSON.stringify([...done]));
    update();
  }
  complete.onclick=()=>save(!done.has(url));
  advance.onclick=()=>{save(true);location.hash=next?.url || base;};
  update();
  const neighbors=el('nav','topic-nav');
  if (pos) neighbors.append(link(all[pos-1].url,'← Previous topic'));
  if (next) neighbors.append(link(next.url,'Next topic →'));
  body.append(el('small',null,lesson.module+' / Lesson '+lesson.id),el('p','lesson-title',lesson.title),el('h1',null,topic.title),article,controls,neighbors);
  const related=Object.entries(course.connections || {}).filter(([,ids])=>ids.includes(lesson.id));
  if (related.length) {
    const links=el('aside','related-course');
    links.append(el('strong',null,'Apply in Agentic AI'));
    related.forEach(([id])=>links.append(link('#'+id,META[idxOf(id)].title)));
    body.append(links);
  }
  layout.append(side,body);
  portal.append(layout);
  article.textContent='Loading topic…';
  loadCourse(course).then(lessons=>{
    if (!layout.isConnected || portal.hidden) return;
    const selected=lessons.find(l=>l.id===lesson.id)?.topics.find(t=>t.id===topic.id);
    if (!selected) throw new Error('Topic unavailable');
    article.innerHTML=selected.body;
    prepareTopic(article);
    complete.disabled=advance.disabled=false;
    localStorage.setItem(courseKey(course,'last'),url);
    localStorage.setItem('learning:lastCourse',course.id);
  }).catch(()=>{
    if (!layout.isConnected) return;
    const retry=el('button','btn-quiet','Retry');
    retry.onclick=route;
    article.replaceChildren(el('p',null,'Unable to load this topic. For offline reading, open Agentic-AI-Reader.html.'),retry);
    if (course.source) article.append(link(course.source+'#ch'+String(lesson.id).padStart(2,'0'),' Open original lesson ↗'));
  });
}
