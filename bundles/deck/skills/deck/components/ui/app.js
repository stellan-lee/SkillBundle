'use strict';
const data=window.DECK_FIXTURE;const workspace=document.querySelector('#workspace');
const main=document.querySelector('#main');const dialog=document.querySelector('#evidence');
const mean=p=>p.events ? p.minutes/p.events : null;
if(data.aEvents.length!==data.after.events || data.aEvents.reduce((s,e)=>s+e.minutes,0)!==data.after.minutes)throw new Error('Fixture totals inconsistent');
const h=(tag,attrs={},...children)=>{const e=document.createElement(tag);for(const [k,v] of Object.entries(attrs)){if(k==='class')e.className=v;else if(k.startsWith('on'))e.addEventListener(k.slice(2),v);else e.setAttribute(k,v);}for(const child of children.flat()){if(child!=null)e.append(child instanceof Node?child:document.createTextNode(String(child)));}return e;};
const button=(label,action,cls='')=>h('button',{class:cls,onclick:action},label);
const metric=(label,value)=>h('div',{class:'metric'},h('span',{class:'muted'},label),h('strong',{},value));
const question=text=>h('div',{class:'question'},'当前分析问题：',text);
function table(headers,rows){return h('table',{},h('thead',{},h('tr',{},headers.map(t=>h('th',{},t)))),h('tbody',{},rows.map(row=>h('tr',{},row.map(t=>h('td',{},t))))));}
function showEvidence(kind='points'){
 const content=document.querySelector('#evidence-content');content.replaceChildren(h('p',{class:'evidence-caption'},data.period+' · 模拟事件记录，仅用于交互演示'));
 if(kind==='events')content.append(table(['开始时间（SGT）','超限分钟'],data.aEvents.map(e=>[e.time,e.minutes])));
 else if(kind==='change')content.append(table(['周期','次数','分钟','平均单次分钟'],[data.before,data.after].map(e=>[e.period,e.events,e.minutes,mean(e)])));
 else content.append(table(['点位','事件次数','累计分钟','平均分钟','数据状态'],data.points.map(p=>[p.id,p.complete?p.events:'—',p.complete?p.minutes:'—',p.complete?mean(p):'—',p.complete?'完整':'未纳入比较'])));
 dialog.showModal();
}
function actions(){return h('div',{class:'actions'},button('查看 A 的发生时段',()=>render('time'),'primary'),button('比较处理前后',()=>render('before-after')),button('生成摘要',()=>render('summary')));}
function bar(value,max,suffix){return h('div',{class:'bar-line'},h('div',{class:'bar-track'},h('div',{class:'bar',style:`width:${value/max*100}%`})),h('span',{class:'value'},`${value} ${suffix}`));}
let summaryDraft=null;
function render(state){
 main.dataset.state=state;workspace.replaceChildren();document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active',b.dataset.go===(state==='time'?'overview':state))); 
 if(state==='overview'){
  workspace.append(h('h1',{},'本周冷藏点位复盘'),question('过去 7 天，哪些冷藏点位反复超限？'));
  workspace.append(h('div',{class:'metrics'},metric('反复超限','2 个点位'),metric('单次长事件','1 个点位'),metric('缺数排除','1 个点位')));
  const panel=h('div',{class:'panel'},h('div',{class:'chart-row head'},h('span',{},'点位'),h('span',{},'超限事件次数'),h('span',{},'累计超限时长')));
  data.points.filter(p=>p.complete).forEach(p=>panel.append(h('div',{class:'chart-row'},h('strong',{},p.id),bar(p.events,8,'次'),bar(p.minutes,240,'分钟'))));
  panel.append(h('div',{class:'excluded'},'E / T-01 数据不完整，未参与比较；不能据此判断表现更好。'));
  workspace.append(panel,h('div',{class:'insight'},'A 和 C 都反复超限；A 平均单次持续时间更长，D 是一次长事件。'),actions());
 }else if(state==='time'){
  const early=data.aEvents.filter(e=>e.hour>=6&&e.hour<9).length;
  workspace.append(h('h1',{},`${data.aEvents.length} 次超限中，${early} 次开始于 06:00–09:00`),question('A 店这些事件集中在什么时段？'));
  const histogram=h('div',{class:'histogram'});
  for(let i=0;i<8;i++){const count=data.aEvents.filter(e=>e.hour>=3*i&&e.hour<3*(i+1)).length;histogram.append(h('div',{class:'bin'},h('strong',{},count),h('div',{class:'col',style:`height:${count/6*190}px`}),h('span',{},`${String(i*3).padStart(2,'0')}:00–${String((i+1)*3).padStart(2,'0')}:00`)));}
  workspace.append(h('div',{class:'panel'},histogram),h('div',{class:'insight'},'开始时间集中在早晨。建议结合这一时段的现场记录核查；当前数据不能确定原因。'),h('div',{class:'actions'},button('查看这 8 次记录',()=>showEvidence('events'),'primary'),button('比较处理前后',()=>render('before-after')),button('加入摘要',()=>render('summary'))));
 }else if(state==='before-after'){
  workspace.append(h('h1',{},'处理之后，有没有真正改善？'),question('比较 A 点位处理前后各 7 天。'));
  workspace.append(h('div',{class:'metrics'},metric('超限次数',`${data.before.events} → ${data.after.events} 次`),metric('累计时长',`${data.before.minutes} → ${data.after.minutes} 分钟`),metric('平均单次',`${mean(data.before)} → ${mean(data.after)} 分钟`)));
  workspace.append(h('div',{class:'change-grid'},h('div',{class:'change-cell'},h('h3',{},'处理前 · '+data.before.period),h('strong',{},data.before.minutes+' 分钟'),'同一演示点位与统计口径'),h('div',{class:'change-cell'},h('h3',{},'处理后 · '+data.after.period),h('strong',{},data.after.minutes+' 分钟'),'数据完整，仍有复发')));
  workspace.append(h('div',{class:'insight'},'发生得更少，但平均单次持续时间尚未缩短。前后对比本身不证明因果作用。'),h('div',{class:'actions'},button('查看比较依据',()=>showEvidence('change')),button('查看发生时段',()=>render('time')),button('生成摘要',()=>render('summary'),'primary')));
 }else if(state==='summary'){
  if(!summaryDraft)summaryDraft=[`A 超限 ${data.after.events} 次、${data.after.minutes} 分钟，平均 ${mean(data.after)} 分钟/次；C 频率接近、平均 ${mean(data.points[1])} 分钟/次。D 单次长事件，E 因缺数排除。`,`处理前 ${data.before.events} 次/${data.before.minutes} 分钟，处理后 ${data.after.events} 次/${data.after.minutes} 分钟；平均单次时长仍为 ${mean(data.after)} 分钟。`,`A 的 ${data.aEvents.length} 次事件中 ${data.aEvents.filter(e=>e.hour>=6&&e.hour<9).length} 次开始于早晨 06:00–09:00，结合现场记录继续核查。`];
  const copy=button('复制摘要',async()=>{try{await navigator.clipboard.writeText('周度复盘摘要\n'+summaryDraft.join('\n'));copy.textContent='已复制';}catch(e){copy.textContent='复制未完成，请手动选择正文';}},'primary');copy.id='copy-summary';
  workspace.append(h('div',{class:'summary-head'},h('div',{},h('h1',{},'总部周会摘要'),h('div',{class:'muted'},'草稿 · 可编辑 · '+data.period)),copy));
  ['主要发现','处理后的变化','建议跟进'].forEach((label,i)=>{
   const field=h('textarea',{'aria-label':label});field.value=summaryDraft[i];field.addEventListener('input',()=>summaryDraft[i]=field.value);
   workspace.append(h('div',{class:'summary-row'},h('div',{class:'row-top'},h('h3',{},label),button('查看依据',()=>showEvidence(i===1?'change':i===2?'events':'points'))),field));
  });
  workspace.append(h('p',{class:'muted'},'示例数据，供使用者复核。编辑仅保留在当前浏览器会话，不自动发送任何内容。'));
 }else throw new Error('Unsupported demo state');
}
document.querySelector('#period').textContent=data.period;
document.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',()=>render(b.dataset.go)));
document.querySelector('#method').addEventListener('click',()=>showEvidence());
document.querySelector('#close-evidence').addEventListener('click',()=>dialog.close());
render('overview');window.DECK_DEMO_READY=true;
