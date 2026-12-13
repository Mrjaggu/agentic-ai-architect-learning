<script>
const META = [
  {"label": "Overview", "title": "Curriculum Overview", "module": "Foundations"},
  {"label": "Ch 1", "title": "The Evolution of AI Systems", "module": "Module A — Foundations"},
  {"label": "Ch 2", "title": "Anatomy of an AI Agent", "module": "Module A — Foundations"},
  {"label": "Ch 3", "title": "Agent Design Patterns", "module": "Module A — Foundations"},
  {"label": "Ch 4", "title": "Agent Graphs & State Machines", "module": "Module B — Orchestration & Harness"},
  {"label": "Ch 5", "title": "Agent Harness Engineering", "module": "Module B — Orchestration & Harness"},
  {"label": "Ch 6", "title": "Backend & System Design for Agent Services", "module": "Module B — Orchestration & Harness"},
  {"label": "Ch 7", "title": "Deploying Agent Systems", "module": "Module B — Orchestration & Harness"},
  {"label": "Ch 8", "title": "Context Engineering", "module": "Module B — Orchestration & Harness"},
  {"label": "Ch 9", "title": "Memory Architecture", "module": "Module B — Orchestration & Harness"},
  {"label": "Ch 10", "title": "Enterprise RAG, Properly", "module": "Module C — Knowledge Architecture"},
  {"label": "Ch 11", "title": "Knowledge Graphs & Graph RAG", "module": "Module C — Knowledge Architecture"},
  {"label": "Ch 12", "title": "Agentic Retrieval & Knowledge Routing", "module": "Module C — Knowledge Architecture"},
  {"label": "Ch 13", "title": "Tools & Function Calling", "module": "Module D — Tools, MCP & Multi-Agent"},
  {"label": "Ch 14", "title": "MCP, A2A & Protocol Stack", "module": "Module D — Tools, MCP & Multi-Agent"},
  {"label": "Ch 15", "title": "Multi-Agent Systems", "module": "Module D — Tools, MCP & Multi-Agent"},
  {"label": "Ch 16", "title": "Agent Observability", "module": "Module E — Production AI"},
  {"label": "Ch 17", "title": "Evals", "module": "Module E — Production AI"},
  {"label": "Ch 18", "title": "Reliability & Cost Engineering", "module": "Module E — Production AI"},
  {"label": "Ch 19", "title": "Security & Guardrails", "module": "Module F — Governance & Platform"},
  {"label": "Ch 20", "title": "Autonomy Levels & Governance", "module": "Module F — Governance & Platform"},
  {"label": "Ch 21", "title": "Enterprise Reference Architecture", "module": "Module F — Governance & Platform"},
  {"label": "Ch 22", "title": "Interview Q&A Bank", "module": "Module F — Governance & Platform"},
  {"label": "Ch 23", "title": "End-to-End Case Studies", "module": "Module F — Governance & Platform"}
];

const secs = document.querySelectorAll('.chapter');
let cur = 0;
// Progress is keyed by stable chapter id. Older builds stored array indices
// ('completed_chapters'); migrate those once using the legacy order.
function loadCompleted() {
  try {
    const ids = localStorage.getItem('completed_ids');
    if (ids) return new Set(JSON.parse(ids));
    const legacy = JSON.parse(localStorage.getItem('completed_chapters') || '[]');
    const migrated = legacy.map(i => (typeof LEGACY_IDS !== 'undefined' ? LEGACY_IDS[i] : null)).filter(Boolean);
    localStorage.setItem('completed_ids', JSON.stringify(migrated));
    return new Set(migrated);
  } catch (e) { return new Set(); }
}
let completedSet = loadCompleted();
const isDone = (i) => completedSet.has(META[i].id);

// Theme Toggle
const themeToggle = document.getElementById('themeToggle');
function setTheme(isDark) {
  document.documentElement.classList.toggle('dark', isDark);
  document.documentElement.classList.toggle('light', !isDark);
  themeToggle.textContent = isDark ? 'Light' : 'Dark';
  themeToggle.setAttribute('aria-label', isDark ? 'Switch to light theme' : 'Switch to dark theme');
  localStorage.setItem('pref_theme', isDark ? 'dark' : 'light');
}
setTheme(localStorage.getItem('pref_theme') === 'dark');
themeToggle.onclick = () => setTheme(!document.documentElement.classList.contains('dark'));

// Sidebar Construction — collapsible module groups with progress counts
const sidebarNav = document.getElementById('sidebarNav');
const modGroups = {};   // module name -> {wrap, header, count, idxs}
let openMods = new Set();
try { openMods = new Set(JSON.parse(localStorage.getItem('open_modules') || '[]')); } catch (e) {}

META.forEach((m, i) => {
  if (!modGroups[m.module]) {
    const wrap = document.createElement('div');
    wrap.className = 'module-group';
    const header = document.createElement('button');
    header.type = 'button';
    header.className = 'module-header';
    const name = document.createElement('span');
    name.className = 'module-name';
    name.textContent = m.module;
    const count = document.createElement('span');
    count.className = 'module-count';
    header.append(name, count);
    const list = document.createElement('div');
    list.className = 'module-list';
    header.onclick = () => {
      const open = !wrap.classList.contains('open');
      wrap.classList.toggle('open', open);
      header.setAttribute('aria-expanded', open);
      if (open) openMods.add(m.module); else openMods.delete(m.module);
      try { localStorage.setItem('open_modules', JSON.stringify([...openMods])); } catch (e) {}
    };
    wrap.append(header, list);
    sidebarNav.appendChild(wrap);
    modGroups[m.module] = { wrap, header, count, list, idxs: [] };
  }
  const g = modGroups[m.module];
  g.idxs.push(i);

  const link = document.createElement('div');
  link.className = 'nav-link';
  link.dataset.index = i;
  link.tabIndex = 0;
  link.setAttribute('role', 'link');

  const cb = document.createElement('div');
  cb.className = 'nav-checkbox' + (isDone(i) ? ' checked' : '');
  cb.textContent = isDone(i) ? '✓' : '';
  cb.title = 'Mark complete';
  cb.onclick = (e) => { e.stopPropagation(); toggleComplete(i); };

  const label = document.createElement('span');
  label.textContent = (m.label.startsWith('Ch ') ? m.label + ' — ' + m.title : m.label);

  link.append(cb, label);
  link.onclick = () => show(i);
  link.onkeydown = (e) => { if (e.key === 'Enter') show(i); };
  g.list.appendChild(link);
});
function setModuleOpen(mod) {
  Object.entries(modGroups).forEach(([k, g]) => {
    const open = k === mod || openMods.has(k);
    g.wrap.classList.toggle('open', open);
    g.header.setAttribute('aria-expanded', open);
  });
}

// Separate tracking for labs/assessments and interview readiness.
function loadSet(key) { try { return new Set(JSON.parse(localStorage.getItem(key) || '[]')); } catch (e) { return new Set(); } }
let labSet = loadSet('labs_done');
let readySet = loadSet('interview_ready');
function toggleIn(set, key) {
  const id = META[cur].id;
  if (set.has(id)) set.delete(id); else set.add(id);
  try { localStorage.setItem(key, JSON.stringify([...set])); } catch (e) {}
  updateProgressUI();
}
document.getElementById('toggleLabBtn').onclick = () => toggleIn(labSet, 'labs_done');
document.getElementById('toggleInterviewBtn').onclick = () => toggleIn(readySet, 'interview_ready');

function updateProgressUI() {
  const chapters = META.filter(m => m.label.startsWith('Ch '));
  const pctOf = (set) => Math.round(chapters.filter(m => set.has(m.id)).length / chapters.length * 100);
  document.getElementById('progressSub').textContent = 'Labs ' + pctOf(labSet) + '%, interview-ready ' + pctOf(readySet) + '%';
  Object.values(modGroups).forEach(g => {
    const n = g.idxs.filter(isDone).length;
    g.count.textContent = n + '/' + g.idxs.length;
    g.wrap.classList.toggle('module-done', n === g.idxs.length);
  });
  const curId = META[cur].id;
  document.getElementById('toggleLabBtn').classList.toggle('on', labSet.has(curId));
  document.getElementById('toggleInterviewBtn').classList.toggle('on', readySet.has(curId));
  document.getElementById('toggleLabBtn').textContent = labSet.has(curId) ? 'Lab done ✓' : 'Lab done';
  document.getElementById('toggleInterviewBtn').textContent = readySet.has(curId) ? 'Interview-ready ✓' : 'Interview-ready';
  document.getElementById('toggleLabBtn').setAttribute('aria-pressed', labSet.has(curId));
  document.getElementById('toggleInterviewBtn').setAttribute('aria-pressed', readySet.has(curId));
  const known = META.filter(m => completedSet.has(m.id)).length;
  const pct = Math.round((known / META.length) * 100);
  document.getElementById('progressPercent').textContent = pct + '%';
  document.getElementById('progressMeterFill').style.width = pct + '%';
  
  document.querySelectorAll('.nav-checkbox').forEach((cb, idx) => {
    const done = isDone(idx);
    cb.classList.toggle('checked', done);
    cb.textContent = done ? '✓' : '';
  });

  document.querySelectorAll('.mod-seg').forEach(sg => sg.classList.toggle('done', isDone(+sg.dataset.idx)));
  const upBtn = secs[cur].querySelector('.up-next-btn');
  if (upBtn) upBtn.textContent = isDone(cur) ? 'Next chapter' : 'Mark complete and continue';
  const card = document.querySelector('.progress-card');
  const zero = known === 0 && labSet.size === 0 && readySet.size === 0;
  card.classList.toggle('is-zero', zero);
  if (zero) {
    document.getElementById('progressPercent').textContent = '';
    document.getElementById('progressSub').textContent = 'Not started. First milestone: the Primer.';
  }
  const toggleBtn = document.getElementById('toggleCompleteBtn');
  toggleBtn.textContent = isDone(cur) ? 'Completed ✓' : 'Mark complete';
  toggleBtn.classList.toggle('on', isDone(cur));
  toggleBtn.setAttribute('aria-pressed', isDone(cur));
  if (cur === 0) renderDashboard();
}

function toggleComplete(idx) {
  const id = META[idx].id;
  if (completedSet.has(id)) completedSet.delete(id);
  else completedSet.add(id);
  try { localStorage.setItem('completed_ids', JSON.stringify([...completedSet])); } catch (e) {}
  updateProgressUI();
}

document.getElementById('toggleCompleteBtn').onclick = () => toggleComplete(cur);

// Show Chapter Function
function show(i, push) {
  leaveCourse();
  closeMenu();
  closeTocPop();
  portal.hidden = true;
  document.body.classList.remove('in-portal');
  markNav('courses');
  document.title = META[i]?.title + ' · Enterprise AI Architect';
  if (META[i]?.id.startsWith('ch')) {
    localStorage.setItem('lastChapter', META[i].id);
    localStorage.setItem('learning:lastCourse', 'agentic');
  }
  cur = Math.max(0, Math.min(META.length - 1, i));
  secs.forEach((s, j) => { s.hidden = j !== cur; });

  document.querySelectorAll('.nav-link').forEach((l, idx) => {
    l.classList.toggle('active', idx === cur);
  });

  document.getElementById('posIndicator').textContent = META[cur].label;
  document.getElementById('prevBtn').disabled = cur === 0;
  document.getElementById('nextBtn').disabled = cur === META.length - 1;

  // Calculate read time
  const currentSec = secs[cur];
  const readMins = readMinutes(cur);
  const wordCount = readMins * 200;
  document.getElementById('readTime').textContent = `~${readMins} min read`;
  document.getElementById('readTime').title = wordCount.toLocaleString() + ' words';
  document.body.classList.toggle('is-home', cur === 0);
  setModuleOpen(META[cur].module);
  buildToc();

  updateProgressUI();

  applyTrack();
  if (push !== false) location.hash = META[cur].id;
  window.scrollTo(0, 0);

  // Re-run Mermaid rendering for current visible section
  renderDiagrams(currentSec);

  // Close sidebar on mobile
  document.getElementById('sidebar').classList.remove('open');
}

function slugify(t) {
  return (t || '').toLowerCase().replace(/[^\w\s-]/g, '').trim().replace(/[\s_]+/g, '-');
}
function hashFragment() {
  const h = decodeURIComponent(location.hash.replace('#', ''));
  return h.includes('/') ? h.split('/').slice(1).join('/') : '';
}
function jumpTo(frag) {
  if (!frag) return;
  const sec = secs[cur];
  if (/^visual-\d+$/.test(frag)) {
    const figure = sec.querySelectorAll('.svg-figure')[Number(frag.slice(7))];
    if (figure) {
      figure.closest('.track-block')?.classList.remove('track-collapsed');
      figure.closest('details')?.setAttribute('open', '');
      figure.scrollIntoView();
    }
    return;
  }
  const want = slugify(frag);
  const target = [...sec.querySelectorAll('.section-card-title, h2, h3')].find(h => slugify(h.textContent).includes(want));
  if (!target) return;
  const box = target.matches('h3') ? target : (target.closest('.section-card') || target);
  const blk = box.closest('.track-block');
  if (blk) blk.classList.remove('track-collapsed');
  setTimeout(() => box.scrollIntoView({ behavior: 'auto', block: 'start' }), 60);
}
function openSection(id, frag) {
  const i = idxOf(id);
  if (i < 0) return;
  history.replaceState(null, '', '#' + id + '/' + frag);
  show(i, false);
  jumpTo(frag);
}
function fromHash() {
  const h = decodeURIComponent(location.hash.replace('#', '')).split('/')[0];
  const i = META.findIndex(m => m.id === h);
  return i >= 0 ? i : 0;
}

// ---- Audience reading paths ----
const trackSelect = document.getElementById('trackSelect');
let curTrack = 'all';
try { curTrack = localStorage.getItem('pref_track') || 'all'; } catch (e) {}
TRACKS.forEach(t => {
  const o = document.createElement('option');
  o.value = t.id; o.textContent = t.label;
  trackSelect.appendChild(o);
});
if (!TRACKS.some(t => t.id === curTrack)) curTrack = 'all';
trackSelect.value = curTrack;
trackSelect.onchange = () => {
  curTrack = trackSelect.value;
  try { localStorage.setItem('pref_track', curTrack); } catch (e) {}
  applyTrack();
  if (cur === 0) renderDashboard();
};
function setTrack(id) {
  curTrack = id; trackSelect.value = id;
  try { localStorage.setItem('pref_track', id); } catch (e) {}
  applyTrack();
}

document.querySelectorAll('.track-block').forEach(block => {
  const peek = document.createElement('button');
  peek.className = 'track-peek';
  peek.type = 'button';
  peek.textContent = '▸ ' + (block.dataset.title || 'Section') + ' — outside your path (open)';
  peek.onclick = () => block.classList.remove('track-collapsed');
  block.insertBefore(peek, block.firstChild);
});

function applyTrack() {
  const sec = secs[cur];
  const blocks = sec.querySelectorAll('.track-block');
  const banner = document.getElementById('trackBanner');
  let shown = 0;
  blocks.forEach(b => {
    const on = curTrack === 'all' || (b.dataset.tracks || '').split(' ').includes(curTrack);
    b.classList.toggle('track-collapsed', !on);
    if (on) shown++;
  });
  if (curTrack === 'all' || blocks.length === 0) {
    banner.hidden = true;
  } else {
    const label = TRACKS.find(t => t.id === curTrack).label;
    banner.hidden = false;
    banner.innerHTML = '<strong>' + label + ' path:</strong> ' + shown + ' of ' + blocks.length +
      ' sections shown. Others are folded, not removed — tap any to open, or choose "Everything".';
  }
}

document.getElementById('prevBtn').onclick = () => stepReader(-1);
document.getElementById('nextBtn').onclick = () => stepReader(1);
window.addEventListener('hashchange', route);

// Wrap Code blocks with Copy Buttons
secs.forEach(sec => {
  sec.querySelectorAll('pre').forEach(pre => {
    if (pre.classList.contains('mermaid')) return;
    const parent = pre.parentNode;
    if (parent.classList.contains('code-container')) return;

    const wrapper = document.createElement('div');
    wrapper.className = 'code-container';

    const header = document.createElement('div');
    header.className = 'code-header';
    const lang = ((pre.querySelector('code') || pre).className.match(/language-(\w+)/) || [])[1];
    const LABELS = { bash: 'Terminal', sh: 'Terminal', shell: 'Terminal', console: 'Output', python: 'Python', py: 'Python', json: 'JSON', yaml: 'YAML', yml: 'YAML', sql: 'SQL', ts: 'TypeScript', typescript: 'TypeScript', js: 'JavaScript', javascript: 'JavaScript' };
    const lab = document.createElement('span');
    lab.textContent = LABELS[lang] || 'Code';
    header.appendChild(lab);
    if (lang === 'console') wrapper.classList.add('is-output');

    const copyBtn = document.createElement('button');
    copyBtn.className = 'copy-code-btn';
    copyBtn.textContent = 'Copy';
    copyBtn.onclick = () => {
      navigator.clipboard.writeText(pre.innerText);
      copyBtn.textContent = 'Copied! ✓';
      setTimeout(() => copyBtn.textContent = 'Copy', 2000);
    };

    header.appendChild(copyBtn);
    parent.insertBefore(wrapper, pre);
    wrapper.appendChild(header);
    wrapper.appendChild(pre);
  });
});

// Scroll Reading Progress
window.onscroll = () => {
  const winScroll = document.documentElement.scrollTop;
  const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
  const scrolled = (winScroll / height) * 100;
  document.getElementById('reading-progress').style.width = scrolled + '%';
};

// Search Engine
const searchModal = document.getElementById('searchModal');
const searchInput = document.getElementById('searchInput');
const searchResults = document.getElementById('searchResults');

function openSearchModal() {
  searchModal.classList.add('open');
  searchInput.focus();
}
function closeSearchModal() {
  searchModal.classList.remove('open');
}

document.getElementById('openSearch').onclick = openSearchModal;
searchModal.onclick = (e) => { if (e.target === searchModal) closeSearchModal(); };

searchInput.oninput = () => {
  const q = searchInput.value.toLowerCase().trim();
  if (!q) {
    searchResults.innerHTML = '<div style="padding:20px;text-align:center;color:var(--muted);font-size:0.9rem;">Type to start searching...</div>';
    return;
  }

  let matches = [];
  secs.forEach((sec, idx) => {
    const text = sec.textContent;
    if (text.toLowerCase().includes(q)) {
      const matchPos = text.toLowerCase().indexOf(q);
      const snippet = text.substring(Math.max(0, matchPos - 40), Math.min(text.length, matchPos + 80)).replace(/\n/g, ' ');
      matches.push({ idx, meta: META[idx], snippet });
    }
  });

  const topics = searchCourses(q);
  if (!matches.length && !topics.length) {
    searchResults.innerHTML = '<div style="padding:20px;text-align:center;color:var(--muted);font-size:0.9rem;">No matching chapters found.</div>';
    return;
  }

  searchResults.innerHTML = '';
  topics.slice(0, 5).forEach(({course,lesson,topic,url})=>{
    const item = el('button','search-item course-hit');
    item.append(el('span','search-item-title',course.title+' · '+lesson.id),el('span','search-item-snippet',topic.title+' · '+lesson.title));
    item.onclick = () => { closeSearchModal(); location.hash = url; };
    searchResults.appendChild(item);
  });
  matches.slice(0, 8).forEach(m => {
    const item = document.createElement('div');
    item.className = 'search-item';
    item.innerHTML = `
      <div class="search-item-title">${m.meta.label === 'Overview' ? 'Overview' : m.meta.label + ' — ' + m.meta.title}</div>
      <div class="search-item-snippet">...${m.snippet}...</div>
    `;
    item.onclick = () => {
      closeSearchModal();
      show(m.idx);
    };
    searchResults.appendChild(item);
  });
};

// Keyboard Shortcuts
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') closeSearchModal();
  if (e.key === '/' && document.activeElement.tagName !== 'INPUT') {
    e.preventDefault();
    openSearchModal();
  }
  if (!portal.hidden || /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) return;
  if (e.key === 'ArrowLeft') stepReader(-1);
  if (e.key === 'ArrowRight') stepReader(1);
});

// Mobile Sidebar Toggle
document.addEventListener('keydown', e=>{
  if (e.key==='Escape') document.getElementById('sidebar').classList.remove('open');
});
document.getElementById('sidebarToggle').onclick = () => {
  document.getElementById('sidebar').classList.toggle('open');
};

// ---- Chapter header: which module this chapter belongs to ----
secs.forEach((sec, i) => {
  const m = META[i];
  if (!m.label.startsWith('Ch ')) return;
  const h1 = sec.querySelector('h1');
  if (!h1) return;
  // module position + segmented module progress
  const grp = modGroups[m.module];
  const inMod = grp ? grp.idxs.filter(k => META[k].label.startsWith('Ch ')) : [i];
  const head = document.createElement('div');
  head.className = 'chapter-head';
  const crumb = document.createElement('div');
  crumb.className = 'chapter-crumb';
  const mod = document.createElement('span');
  mod.className = 'crumb-module';
  mod.textContent = m.module.replace(' — ', ': ');
  const pos = document.createElement('span');
  pos.className = 'crumb-pos';
  pos.textContent = 'Chapter ' + (inMod.indexOf(i) + 1) + ' of ' + inMod.length + ' in this module';
  crumb.append(mod, pos);
  const segs = document.createElement('div');
  segs.className = 'mod-segs';
  segs.setAttribute('aria-hidden', 'true');
  inMod.forEach(k => {
    const sg = document.createElement('span');
    sg.className = 'mod-seg' + (k === i ? ' current' : '');
    sg.dataset.idx = k;
    segs.appendChild(sg);
  });
  head.append(crumb, segs);
  h1.parentNode.insertBefore(head, h1);

  // takeaway: the interview-ready lines move to the end of the chapter
  const take = sec.querySelector('.section-interview');
  if (take) {
    const t = take.querySelector('.section-card-title');
    if (t) t.textContent = 'Takeaway: say it in an interview';
    (take.closest('.track-block') || take).remove();
    sec.appendChild(take.closest('.track-block') || take);
  }

  // Q&A: answers behind "Show answer"
  const qaBody = sec.querySelector('.section-qa .section-card-body');
  let qN = 0;
  if (qaBody) {
    let ans = null;
    [...qaBody.children].forEach(node => {
      const st = node.matches('p') && node.querySelector(':scope > strong:first-child');
      if (st && /^Q\d/.test(st.textContent)) {
        qN++;
        node.classList.add('qa-q');
        const btn = document.createElement('button');
        btn.type = 'button'; btn.className = 'qa-reveal'; btn.textContent = 'Show answer';
        btn.setAttribute('aria-expanded', 'false');
        ans = document.createElement('div');
        ans.className = 'qa-answer'; ans.hidden = true;
        const box = ans;
        btn.onclick = () => { box.hidden = !box.hidden; btn.textContent = box.hidden ? 'Show answer' : 'Hide answer'; btn.setAttribute('aria-expanded', String(!box.hidden)); };
        node.after(btn, ans);
      } else if (ans && node !== ans && !node.classList.contains('qa-reveal')) {
        ans.appendChild(node);
      }
    });
    if (qN) {
      const tools = document.createElement('div');
      tools.className = 'qa-tools';
      const note = document.createElement('span');
      note.textContent = 'Answer each question yourself first, then check.';
      const all = document.createElement('button');
      all.type = 'button'; all.className = 'qa-reveal'; all.textContent = 'Show all answers';
      all.onclick = () => {
        const open = all.textContent === 'Show all answers';
        qaBody.querySelectorAll('.qa-answer').forEach(x => { x.hidden = !open; });
        qaBody.querySelectorAll('.qa-q + .qa-reveal').forEach(x => { x.textContent = open ? 'Hide answer' : 'Show answer'; x.setAttribute('aria-expanded', String(open)); });
        all.textContent = open ? 'Hide all answers' : 'Show all answers';
      };
      tools.append(note, all);
      qaBody.prepend(tools);
    }
  }

  // pills: time, lab, questions
  const pills = document.createElement('div');
  pills.className = 'chapter-pills';
  const pill = (t) => { const p = document.createElement('span'); p.textContent = t; pills.appendChild(p); };
  pill('~' + readMinutes(i) + ' min read');
  if (sec.querySelector('.section-lab')) pill('Hands-on lab');
  if (qN) pill(qN + ' interview questions');

  // what you'll learn
  const glance = document.createElement('div');
  glance.className = 'chapter-glance';
  const outLi = [...sec.querySelectorAll('.section-path li')].find(li => /You will be able to/.test(li.textContent));
  if (outLi) {
    const lt = document.createElement('div');
    lt.className = 'learn-title'; lt.textContent = "What you'll learn";
    const ul = document.createElement('ul');
    ul.className = 'learn-list';
    outLi.textContent.replace(/^\s*You will be able to:?\s*/, '').replace(/\.\s*$/, '').split(/;\s+/).forEach(x => {
      const li = document.createElement('li');
      li.textContent = x.charAt(0).toUpperCase() + x.slice(1);
      ul.appendChild(li);
    });
    glance.append(lt, ul);
  }
  const figN = sec.querySelectorAll('.svg-figure').length;
  const jumps = [
    ['.svg-figure', figN > 1 ? figN + ' diagrams' : 'Architecture diagram'],
    ['.section-worked', 'Worked example'],
    ['.section-failure', 'Failure story'],
    ['.section-lab', 'Hands-on lab'],
    ['.section-qa', 'Interview questions'],
    ['.section-interview', 'Takeaway'],
  ];
  const nav = document.createElement('nav');
  nav.className = 'glance-links';
  nav.setAttribute('aria-label', 'Jump to');
  jumps.forEach(([sel, label]) => {
    const target = sec.querySelector(sel);
    if (!target) return;
    const b = document.createElement('button');
    b.type = 'button';
    b.textContent = label;
    b.onclick = () => {
      const blk = target.closest('.track-block');
      if (blk) blk.classList.remove('track-collapsed');
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
    nav.appendChild(b);
  });
  if (nav.children.length) glance.appendChild(nav);
  h1.after(pills);
  if (glance.children.length) pills.after(glance);

  const nxt = META[i + 1];
  if (nxt) {
    const card = document.createElement('div');
    card.className = 'up-next';
    const txt = document.createElement('div');
    const k = document.createElement('div'); k.className = 'up-next-label'; k.textContent = 'Up next';
    const t = document.createElement('div'); t.className = 'up-next-title'; t.textContent = nxt.label + ' — ' + nxt.title;
    const mm = document.createElement('div'); mm.className = 'up-next-module'; mm.textContent = nxt.module.replace(' — ', ': ');
    txt.append(k, t, mm);
    const go = document.createElement('button');
    go.type = 'button'; go.className = 'btn-primary up-next-btn';
    go.onclick = () => { if (!isDone(i)) toggleComplete(i); show(i + 1); };
    card.append(txt, go);
    sec.appendChild(card);
  }
});

// ---- On this page ----
const toc = document.getElementById('pageToc');
function buildToc() {
  toc.innerHTML = '';
  const sec = secs[cur];
  const heads = [...sec.querySelectorAll('h2, .section-card-title')].filter(h => !h.closest('.dashboard') && !h.closest('details:not([open])') && !h.closest('.up-next'));
  if (cur === 0 || heads.length < 4) { toc.hidden = true; document.body.classList.remove('has-toc'); closeTocPop(); return; }
  toc.hidden = false;
  document.body.classList.add('has-toc');
  const title = document.createElement('div');
  title.className = 'toc-title';
  title.textContent = 'On this page';
  toc.appendChild(title);
  const links = heads.map((h, k) => {
    if (!h.id) h.id = META[cur].id + '-s' + k;
    const a = document.createElement('a');
    a.href = '#' + META[cur].id;
    a.textContent = h.textContent.replace(/^[^\w(]+/, '').trim();
    a.onclick = (e) => { e.preventDefault(); const blk = h.closest('.track-block'); if (blk) blk.classList.remove('track-collapsed'); h.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    toc.appendChild(a);
    return a;
  });
  tocState = { heads, links };
  updateTocActive();
  tocPop.innerHTML = '';
  heads.forEach((h, k) => {
    const a = document.createElement('a');
    a.href = '#' + META[cur].id;
    a.textContent = links[k].textContent;
    a.onclick = (e) => { e.preventDefault(); closeTocPop(); links[k].onclick(e); };
    tocPop.appendChild(a);
  });
}
const tocBtn = document.createElement('button');
tocBtn.type = 'button'; tocBtn.id = 'tocToggle'; tocBtn.textContent = 'On this page';
tocBtn.setAttribute('aria-expanded', 'false'); tocBtn.setAttribute('aria-controls', 'tocPop');
const tocPop = document.createElement('nav');
tocPop.id = 'tocPop'; tocPop.className = 'toc-pop'; tocPop.hidden = true; tocPop.setAttribute('aria-label', 'On this page');
document.getElementById('posIndicator').after(tocBtn);
document.body.appendChild(tocPop);
function closeTocPop() { tocPop.hidden = true; tocBtn.setAttribute('aria-expanded', 'false'); }
tocBtn.onclick = () => { const open = tocPop.hidden; tocPop.hidden = !open; tocBtn.setAttribute('aria-expanded', String(open)); };
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeTocPop(); });
document.addEventListener('click', e => { if (!tocPop.hidden && !tocPop.contains(e.target) && e.target !== tocBtn) closeTocPop(); });
let tocState = null;
function updateTocActive() {
  if (!tocState || toc.hidden) return;
  let k = 0;
  tocState.heads.forEach((h, j) => { if (h.getBoundingClientRect().top < 140) k = j; });
  tocState.links.forEach((l, j) => l.classList.toggle('active', j === k));
}
window.addEventListener('scroll', updateTocActive, { passive: true });

// ---- Dashboard (overview) ----
const idxOf = id => META.findIndex(m => m.id === id);
function el(tag, cls, text) { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
function chapterBtn(id, cls) {
  const i = idxOf(id); if (i < 0) return el('span');
  const b = el('button', cls || 'chip', META[i].label + ' — ' + META[i].title);
  b.type = 'button';
  if (isDone(i)) b.classList.add('done');
  b.onclick = () => show(i);
  return b;
}
function nextUnread(ids) {
  const list = ids || META.map(m => m.id).filter(id => META[idxOf(id)].label.startsWith('Ch '));
  return list.find(id => !completedSet.has(id)) || null;
}
function readMinutes(i) {
  const c = secs[i].cloneNode(true);
  c.querySelectorAll('.svg-figure, .visual-diagram-card, .diagram-box, svg, .chapter-glance, .up-next').forEach(n => n.remove());
  const words = (c.textContent || '').split(/\s+/).filter(Boolean).length;
  return Math.max(1, Math.round(words / 200));
}
function milestone(doneN, labsN, readyN, total, nextId) {
  const box = el('div', 'milestone');
  if (doneN === 0) {
    box.appendChild(el('div', 'milestone-title', 'Your learning journey starts here'));
    const i = idxOf('ch00');
    box.appendChild(el('p', 'milestone-text', 'First milestone: finish Ch 0, the Primer — about ' + readMinutes(i) + ' minutes. Progress is saved in this browser only.'));
    return box;
  }
  const g = nextId ? modGroups[META[idxOf(nextId)].module] : null;
  if (g) {
    const left = g.idxs.filter(k => !isDone(k)).length;
    box.appendChild(el('div', 'milestone-title', 'Next milestone: finish ' + META[g.idxs[0]].module.replace(' — ', ': ')));
    box.appendChild(el('p', 'milestone-text', left + (left === 1 ? ' chapter' : ' chapters') + ' left in this module.'));
  } else {
    box.appendChild(el('div', 'milestone-title', 'Every chapter read'));
  }
  const bar = el('div', 'meter'); const fill = el('div', 'meter-fill');
  fill.style.width = Math.round(doneN / total * 100) + '%'; bar.appendChild(fill); box.appendChild(bar);
  box.appendChild(el('p', 'milestone-stats', doneN + ' of ' + total + ' chapters read, ' + labsN + (labsN === 1 ? ' lab' : ' labs') + ' done, ' + readyN + ' interview-ready. Saved in this browser only.'));
  return box;
}
const ARCH = {
  sides: [
    ['Governance and security', ['ch19', 'ch20', 'ch37']],
    ['Observability, evals and SRE', ['ch16', 'ch17', 'ch18', 'ch29']],
  ],
  layers: [
    ['Channels: chat, voice, documents', ['ch34', 'ch35']],
    ['Tools and protocols: MCP, A2A', ['ch13', 'ch14']],
    ['Agents and orchestration', ['ch02', 'ch03', 'ch04', 'ch05', 'ch15']],
    ['Models and inference', ['ch24', 'ch32']],
    ['Knowledge: context, memory, RAG, graphs', ['ch08', 'ch09', 'ch10', 'ch11', 'ch12']],
    ['Platform: backend, deployment, control plane, cost', ['ch06', 'ch07', 'ch36', 'ch38']],
  ],
};
function chRange(ids) {
  const n = ids.map(id => parseInt(id.slice(2), 10)).sort((x, y) => x - y);
  const out = [];
  for (let k = 0; k < n.length; k++) {
    let j = k;
    while (j + 1 < n.length && n[j + 1] === n[j] + 1) j++;
    out.push(j > k + 1 ? n[k] + '–' + n[j] : (j === k + 1 ? n[k] + ', ' + n[j] : String(n[k])));
    k = j;
  }
  return 'Ch ' + out.join(', ');
}
function archBlock(cls, name, ids) {
  const b = el('button', cls); b.type = 'button';
  const all = ids.every(id => completedSet.has(id));
  if (all) b.classList.add('done');
  b.append(el('span', 'arch-name', name), el('span', 'arch-chs', chRange(ids)));
  b.title = 'Open ' + chRange(ids).replace(/, (?=[^,]*$)/, ' and ');
  b.onclick = () => show(idxOf(ids.find(id => !completedSet.has(id)) || ids[0]));
  return b;
}
function archVisual() {
  const fig = el('figure', 'arch');
  fig.appendChild(el('figcaption', 'arch-cap', 'The system you will design: an AI platform for a regulated bank. Each layer opens the chapters that teach it.'));
  const grid = el('div', 'arch-grid');
  grid.appendChild(archBlock('arch-side arch-left', ARCH.sides[0][0], ARCH.sides[0][1]));
  const stack = el('div', 'arch-stack');
  ARCH.layers.forEach(([n, ids]) => stack.appendChild(archBlock('arch-layer', n, ids)));
  grid.appendChild(stack);
  grid.appendChild(archBlock('arch-side arch-right', ARCH.sides[1][0], ARCH.sides[1][1]));
  fig.appendChild(grid);
  return fig;
}
const openMapMods = new Set();
function renderDashboard() {
  const root = document.getElementById('dashboard');
  if (!root) return;
  root.innerHTML = '';
  const chapters = META.filter(m => m.label.startsWith('Ch '));
  const doneN = chapters.filter(m => completedSet.has(m.id)).length;
  const labsN = chapters.filter(m => labSet.has(m.id)).length;
  const readyN = chapters.filter(m => readySet.has(m.id)).length;
  const path = DASH.paths.find(p => p.id === curTrack);

  // Hero
  const hero = el('section', 'dash-hero');
  const heroText = el('div', 'dash-hero-text');
  heroText.appendChild(el('h1', 'dash-title', 'Learn to design, build, run and defend enterprise AI systems.'));
  heroText.appendChild(el('p', 'dash-lede', (DASH.chapters - 1) + ' chapters and a primer in ' + (DASH.modules.length - 1) +
    ' modules, built around one running design: an AI platform for a regulated bank. Each chapter ends with something you can build and defend in an interview.'));
  const ctas = el('div', 'dash-ctas');
  const nextId = nextUnread(path ? path.chapters : null) || nextUnread();
  if (doneN === 0 && !path) {
    const b = el('button', 'btn-primary', 'Start with the Primer'); b.type = 'button'; b.onclick = () => show(idxOf('ch00')); ctas.appendChild(b);
    const b2 = el('button', 'btn-quiet', 'Choose a reading path'); b2.type = 'button';
    b2.onclick = () => document.getElementById('dash-paths').scrollIntoView({ behavior: 'smooth' }); ctas.appendChild(b2);
  } else if (nextId) {
    const i = idxOf(nextId);
    const b = el('button', 'btn-primary', 'Continue: ' + META[i].label + ' — ' + META[i].title); b.type = 'button'; b.onclick = () => show(i); ctas.appendChild(b);
  }
  ctas.appendChild(link('#courses','All courses','btn-quiet'));
  heroText.appendChild(ctas);
  heroText.appendChild(milestone(doneN, labsN, readyN, chapters.length, nextId));
  const stats = archVisual();
  hero.append(heroText, stats);
  root.appendChild(hero);

  addFlagship(root);

  // Reading paths
  const paths = el('section', 'dash-block'); paths.id = 'dash-paths';
  paths.appendChild(el('h2', 'dash-h', 'Pick a reading path'));
  paths.appendChild(el('p', 'dash-sub', 'Your path folds away sections meant for other readers, in every chapter. Nothing is removed — folded sections open with a tap.'));
  const pl = el('div', 'path-list');
  DASH.paths.forEach(p => {
    const item = el('div', 'path' + (p.id === curTrack ? ' selected' : ''));
    const head = el('button', 'path-head'); head.type = 'button';
    head.setAttribute('aria-pressed', p.id === curTrack);
    head.append(el('span', 'path-name', p.label), el('span', 'path-blurb', p.blurb));
    head.onclick = () => { setTrack(p.id === curTrack ? 'all' : p.id); renderDashboard(); };
    const chs = el('div', 'path-chapters');
    p.chapters.forEach(id => chs.appendChild(chapterBtn(id)));
    item.append(head, chs);
    pl.appendChild(item);
  });
  paths.appendChild(pl);
  root.appendChild(paths);

  // Course map — the modules as a layered stack, one square per chapter
  const map = el('section', 'dash-block');
  map.appendChild(el('h2', 'dash-h', 'The course, as a system'));
  map.appendChild(el('p', 'dash-sub', 'Modules stack the way the platform does: build the agents, connect knowledge and tools, run them in production, scale the platform, then prove it. Each square is a chapter.'));
  const stack = el('div', 'course-map');
  let lastStage = '';
  DASH.modules.forEach(mod => {
    const idxs = META.map((m, i) => m.module === mod.key ? i : -1).filter(i => i >= 0);
    if (mod.stage !== lastStage) { lastStage = mod.stage; stack.appendChild(el('div', 'map-stage', mod.stage)); }
    const n = idxs.filter(isDone).length;
    const layer = el('div', 'map-layer' + (n === idxs.length ? ' complete' : ''));
    const lead = el('button', 'map-lead'); lead.type = 'button';
    const isOpen = openMapMods.has(mod.key);
    lead.setAttribute('aria-expanded', String(isOpen));
    lead.append(el('span', 'map-letter', mod.letter || '0'), el('span', 'map-name', mod.name), el('span', 'map-caret', isOpen ? 'Hide chapters' : 'Show chapters'));
    lead.onclick = () => { if (openMapMods.has(mod.key)) openMapMods.delete(mod.key); else openMapMods.add(mod.key); renderDashboard(); };
    const body = el('div', 'map-body');
    body.appendChild(el('span', 'map-blurb', mod.blurb));
    const ticks = el('div', 'map-ticks');
    idxs.forEach(i => {
      const t = el('button', 'tick' + (isDone(i) ? ' done' : '') + (labSet.has(META[i].id) ? ' lab' : ''));
      t.type = 'button';
      t.title = META[i].label + ' — ' + META[i].title + (isDone(i) ? ' (read)' : '');
      t.setAttribute('aria-label', t.title);
      t.onclick = () => show(i);
      ticks.appendChild(t);
    });
    body.appendChild(ticks);
    layer.append(lead, body, el('span', 'map-count', n + '/' + idxs.length));
    if (isOpen) {
      layer.classList.add('open');
      const list = el('ol', 'map-chapters');
      idxs.forEach(i => {
        const li = el('li', isDone(i) ? 'done' : null);
        const b = el('button', null, META[i].label + ' — ' + META[i].title); b.type = 'button';
        b.onclick = () => show(i);
        li.appendChild(b);
        if (isDone(i)) li.appendChild(el('span', 'map-ch-state', 'Read'));
        else if (labSet.has(META[i].id)) li.appendChild(el('span', 'map-ch-state', 'Lab done'));
        list.appendChild(li);
      });
      layer.appendChild(list);
    }
    stack.appendChild(layer);
  });
  map.appendChild(stack);
  root.appendChild(map);

  addPortfolio(root);

  addPractice(root, readyN, chapters);

  // Author
  const au = el('section', 'dash-author');
  const t = el('div', 'author-text');
  t.appendChild(el('h2', 'dash-h', 'Who wrote this'));
  const p1 = el('p', null, 'Ajay Jangid — an AI architect with 7+ years of experience across AI/ML, NLP, search and information retrieval, specializing in designing production-grade generative AI, agentic workflows and multi-agent platforms.');
  t.appendChild(p1);
  const links = el('div', 'author-links');
  [['LinkedIn', 'https://www.linkedin.com/in/ajayjangid21/'], ['Medium', 'https://medium.com/@jangidajay271'], ['Email', 'mailto:jangidajay271@gmail.com']].forEach(([l, h]) => {
    const a = el('a', null, l); a.href = h; if (!h.startsWith('mailto')) { a.target = '_blank'; a.rel = 'noopener'; } links.appendChild(a);
  });
  t.appendChild(links);
  au.appendChild(t);
  root.appendChild(au);
}

function addFlagship(root) {
  // The flagship project: one application, six milestones
  const B = DASH.build;
  const fx = el('section', 'flagship');
  const fxMain = el('div', 'flagship-main');
  fxMain.appendChild(el('div', 'flagship-label', 'The project you build'));
  fxMain.appendChild(el('h2', 'flagship-title', 'Build the Enterprise Banking Agent'));
  fxMain.appendChild(el('p', 'flagship-what', 'One Python application, grown over six milestones — from a designed workflow to a deployed service. Each milestone has a design decision, a failure you reproduce on purpose, and a result a command checks for you.'));
  const steps = el('ol', 'build-steps');
  B.milestones.forEach(m => {
    const li = el('li', 'build-step');
    const txt = el('div', 'build-text');
    txt.append(el('span', 'build-title', m.title), el('span', 'build-result', m.result));
    const chs = el('div', 'build-chapters');
    m.chapters.forEach(id => {
      const i = idxOf(id);
      if (i < 0) return;
      const b = el('button', 'mini' + (isDone(i) ? ' done' : ''), META[i].label); b.type = 'button';
      b.title = META[i].title; b.onclick = () => show(i);
      chs.appendChild(b);
    });
    li.append(txt, chs);
    steps.appendChild(li);
  });
  fxMain.appendChild(steps);
  const fxSide = el('div', 'flagship-side');
  const facts = el('dl', 'flagship-facts');
  [['Code', 'Python 3.10+, standard library'], ['Runs', 'Offline, in Colab or locally'], ['Model', 'Deterministic, or any OpenAI-compatible LLM'],
   ['Deploys to', 'AWS ECS or Azure Container Apps'], ['Checks', 'python -m bankagent milestone 1–6']].forEach(([k, v]) => { facts.append(el('dt', null, k), el('dd', null, v)); });
  const go = el('a', 'btn-primary', 'Open the project'); go.href = B.url; go.target = '_blank'; go.rel = 'noopener';
  const setup = el('a', 'btn-quiet', 'Setup: Colab or local'); setup.href = B.setup; setup.target = '_blank'; setup.rel = 'noopener';
  const btns = el('div', 'flagship-buttons'); btns.append(go, setup);
  fxSide.append(facts, btns);
  fx.append(fxMain, fxSide);
  root.appendChild(fx);
}

function addPortfolio(root) {
  // Portfolio
  const proj = el('section', 'dash-block');
  proj.appendChild(el('h2', 'dash-h', 'Five portfolio projects'));
  proj.appendChild(el('p', 'dash-sub', 'Built along the way from each chapter\'s required deliverable, with synthetic banking data. Each one answers a question a hiring panel will ask.'));
  const plist = el('ol', 'project-list');
  DASH.projects.forEach(p => {
    const li = el('li', 'project');
    const main = el('div', 'project-main');
    main.append(el('h3', 'project-name', p.name), el('p', 'project-what', p.what), el('p', 'project-proves', 'Shows that you ' + p.proves));
    const side = el('div', 'project-side');
    side.appendChild(el('div', 'project-label', 'Built in'));
    const cl = el('div', 'project-chapters');
    p.chapters.forEach(id => { const i = idxOf(id); if (i < 0) return; const b = el('button', 'mini', META[i].label); b.type = 'button'; b.title = META[i].title; if (isDone(i)) b.classList.add('done'); b.onclick = () => show(i); cl.appendChild(b); });
    side.appendChild(cl);
    if (p.link) { const a = el('a', 'project-link', 'Open the code'); a.href = p.link; a.target = '_blank'; a.rel = 'noopener'; side.appendChild(a); }
    else side.appendChild(el('div', 'project-status', 'Repository not published yet'));
    li.append(main, side); plist.appendChild(li);
  });
  proj.appendChild(plist);
  root.appendChild(proj);
}

function addPractice(root, readyN, chapters) {
  // Interview practice
  const iv = el('section', 'dash-block');
  iv.appendChild(el('h2', 'dash-h', 'Interview practice'));
  iv.appendChild(el('p', 'dash-sub', 'You are interview-ready on ' + readyN + ' of ' + chapters.length + ' chapters. Mark a chapter ready once you can explain, implement, debug, scale and defend it.'));
  const grid = el('div', 'practice');
  const items = [
    ['ch40', DASH.interview.questions + ' graded questions', 'Senior, Architect and Principal level, with model answers hidden until you try.'],
    ['ch40/live-build-round', 'Live build and project deep dives', 'A 75-minute POC round and five-round drills on each portfolio project.'],
    ['ch41', DASH.interview.cases + ' design case studies', 'Banking, healthcare, retail, telecom — and the full bank AI platform.'],
    ['ch42', DASH.interview.decisions + ' decision challenges', 'Choose, justify, name the failure, defend it. Then write the ADR.'],
    ['ch22', 'Quick-recall answers', 'The 30-second answer to the questions that come up most.'],
    ['ch43', 'Leadership and strategy', 'ROI, board-level risk and the one-page executive memo.'],
  ];
  items.forEach(([id, t, d]) => {
    const b = el('button', 'practice-item'); b.type = 'button';
    b.append(el('span', 'practice-title', t), el('span', 'practice-desc', d));
    b.onclick = () => { location.hash = id; };
    grid.appendChild(b);
  });
  iv.appendChild(grid);
  root.appendChild(iv);
}

// Keep navigation available while the optional diagram renderer loads.
let diagramReady = false;
function renderDiagrams(section) {
  const nodes = section.querySelectorAll('.mermaid:not([data-processed])');
  if (diagramReady && nodes.length) {
    mermaid.run({nodes}).catch(error => console.warn('Diagram rendering failed', error));
  }
}
document.addEventListener('DOMContentLoaded', () => {
  if (!window.mermaid) return;
  mermaid.initialize({
    startOnLoad: false,
    theme: 'dark',
    themeVariables: {
      fontFamily: 'IBM Plex Sans, sans-serif',
      primaryColor: '#1f6f7f',
      primaryTextColor: '#ffffff',
      lineColor: '#5fb8c8',
      secondaryColor: '#1b2a36',
      tertiaryColor: '#171b26'
    }
  });
  diagramReady = true;
  renderDiagrams(topicNavigation ? coursePage : portal.hidden ? secs[cur] : portal);
});

// Portal entry
connectCourses();
route();
</script>
