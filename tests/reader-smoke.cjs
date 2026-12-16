const fs=require('fs'),assert=require('assert'),{JSDOM,VirtualConsole}=require('jsdom');
(async()=>{
for(const file of ['index.html','Agentic-AI-Reader.html']){
const errors=[],vc=new VirtualConsole();vc.on('jsdomError',e=>{errors.push(e);console.error(e.message.slice(0,200))})
const dom=new JSDOM(fs.readFileSync(file,'utf8'),{url:'https://course.test/#courses',runScripts:'dangerously',virtualConsole:vc,beforeParse(w){w.ResizeObserver=class{observe(){}};w.fetch=async()=>{throw Error('Unexpected network dependency')};w.scrollTo=()=>{};w.HTMLElement.prototype.scrollIntoView=()=>{};w.confirm=()=>true}})
const w=dom.window,d=w.document,q=s=>d.querySelector(s),all=s=>[...d.querySelectorAll(s)],button=t=>all('button').find(b=>b.textContent===t)
const go=async hash=>{w.history.replaceState(null,'','#'+hash);w.route();await new Promise(r=>setImmediate(r))}
assert.equal(all('.course-card').length,5)
for(const page of ['home','resources','design','board','interview','plan','tracker','labs','failures','calculators','governance','system','inference','rag','ch20','ch41']) await go(page)
await go('design')
assert.equal(all('#portal a[href$="/brief"]').length,30)
await go('board')
assert.equal(all('#portal a[href$="/defense"]').length,30)
await go('system/1/learn')
assert.equal(all('[data-stage]').length,17)
assert(!q('#coursePage .meta-toggle').disabled)
await go('system/5')
assert(q('[data-guide]'))
const pool=q('[data-sizing]'), demand=pool.querySelector('input')
assert(pool.textContent.includes('11 active'))
demand.value=1500;pool.oninput()
assert(pool.textContent.includes('27 active'))
q('[data-stage]').click()
await go('system/5/practice')
await go('system/5/learn')
assert(q('[data-stage]').checked && !all('[data-stage]')[1].checked)
q('#coursePage .meta-toggle').click()
assert(all('[data-stage]').every(s=>s.checked))
q('#coursePage .meta-toggle').click()
assert(all('[data-stage]').every(s=>!s.checked))
await go('system/5/practice')
await go('technical')
for(let i=0;i<3;i++)q('#portal .feature button').click()
assert(q('#portal .feature').textContent.includes('strong answer'))
await go('failures')
all('#portal .recap').forEach((card,i)=>card.querySelectorAll('button')[[1,0,1,0,0,1][i]].click())
assert(q('#portal').textContent.includes('6 of 6'))
await go('plan');for(let i=0;i<4;i++){let s=q('.plan-track');s.selectedIndex=i;s.onchange();assert.equal(all('.schedule input').length,30);assert.equal(new Set(all('.schedule a').map(a=>a.hash)).size,30)}
await go('calculators');assert(q('.calc-results').textContent.includes('62,500'));q('.calc-grid input').value=0;q('.calc-grid input').oninput();assert(q('.calc-results').textContent.includes('Check'))
await go('system/1/brief');button('Start timer').click();button('Pause').click()
for(const input of all('.rating-line select')){input.value='5';input.onchange()}
button('Record attempt').click()
await go('readiness');assert(q('#portal').textContent.includes('100/100'))
for(const c of ['system','governance','inference','rag']){
const lessons=JSON.parse(fs.readFileSync('reader/content/'+c+'.json'))
for(const l of lessons)for(const t of l.topics){
 const url=c+'/'+l.id+'/'+t.id;await go(url)
 assert(q('.topic-article')?.textContent.length>30 && !q('.topic-article').textContent.includes('Unable to load this topic'),url)
 assert(!q('#coursePage .meta-toggle').disabled,url)
 assert(!q('.topic-article textarea'),url)
 if(c==='system' && t.id==='practice'){
   const answer=q('.case-check details')
   assert(!answer.open)
   for(const choice of ['False','True']){
     q('[data-correct="'+choice+'"]').click()
     assert(answer.open)
     assert.equal(q('.case-check [role=status]').textContent.startsWith('Correct.'),choice==='True')
   }
 }
 if(c==='system' && t.id==='learn'){
   assert.equal(all('[data-stage]').length,17)
   assert.equal(all('.design-modes a').length,3)
   assert(q('.decision-map') && q('[data-sizing] output').textContent.includes('active'))
   const versions=all('[data-evolution] button')
   assert.equal(versions.length,7)
   assert.equal(all('.version-map span').length,7)
   versions.forEach((v,i)=>{v.click();assert.equal(all('[data-evolution] li:not([hidden])').length,i+1)})
 }
 if(c==='system' && t.id==='solution'){
   assert(q('.decision-map') && q('.topic-article pre code'))
   assert.equal(all('.outcomes strong').length,2)
   const tabs=all('.trace-tabs button'),panels=all('.trace-readout > div')
   for(const i of [1,0]){
     tabs[i].click()
     assert(!panels[i].hidden && panels[1-i].hidden)
     assert.equal(tabs[i].getAttribute('aria-pressed'),'true')
   }
 }
 if(c==='system' && ['brief','defense'].includes(t.id))assert.equal(all('.rating-line').length,8)
}
console.log(file,c,lessons.length)}
assert.equal(errors.length,0);w.close()
}
})().catch(e=>{console.error(e);process.exit(1)})
