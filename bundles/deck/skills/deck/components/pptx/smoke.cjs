#!/usr/bin/env node
/** Deterministic component smoke deck; NOT a completed customer proposal.
 * node smoke.cjs output.pptx cash-result.json [optional-ui.png]
 * Requires locally available pptxgenjs. Use DECK_FONT for a locally installed font.
 */
const fs=require('node:fs');const path=require('node:path');const pptxgen=require('pptxgenjs');
const {DEFAULT_THEME,base,text,metric,lineChart,imageContain}=require('./primitives.cjs');
async function main(){
 const out=process.argv[2],model=process.argv[3],image=process.argv[4];
 if(!out||!model) throw new Error('Usage: node smoke.cjs output.pptx cash-result.json [ui.png]');
 if(fs.existsSync(out)) throw new Error('Refusing to overwrite existing output');
 const cash=JSON.parse(fs.readFileSync(model,'utf8'));
 const pptx=new pptxgen();pptx.layout='LAYOUT_WIDE';pptx.author='Deck Bundle';pptx.subject='Local component smoke test';pptx.title='Deck bundle smoke test';pptx.company='';pptx.lang='zh-CN';
 const theme={...DEFAULT_THEME,fontFace:process.env.DECK_FONT||DEFAULT_THEME.fontFace};
 let slide=base(pptx,{id:'smoke.intro',title:'从管理问题，到可复核的工作成果',subtitle:'组件烟雾测试 · 非客户方案',page:'01',theme,disclosure:'Generic starter — replace content and validate against the current brief.'});
 text(slide,'提出问题\n看见结果\n继续调查',{x:.85,y:2,w:5.1,h:2.5},{fontSize:36,bold:true,breakLine:true},theme);
 text(slide,'一个主流程\n按需引用脚本、组件与规则\n先渲染，再检查，最后交付',{x:7,y:2.3,w:5.4,h:2.0},{fontSize:22,color:theme.muted},theme);
 slide=base(pptx,{id:'smoke.product',title:'发生得更少，平均单次时长尚未缩短',subtitle:'模拟事件数据，只用于演示表达方式',page:'02',theme,disclosure:'Simulated prototype, not measured product performance.'});
 metric(slide,{label:'超限事件',value:'14 → 8 次',box:{x:.8,y:1.8,w:3.7,h:1.2},theme});
 metric(slide,{label:'累计时长',value:'420 → 240 分钟',box:{x:4.9,y:1.8,w:3.8,h:1.2},theme});
 metric(slide,{label:'平均单次',value:'30 → 30 分钟',box:{x:9,y:1.8,w:3.5,h:1.2},theme});
 if(image){imageContain(slide,{path:image,pixelWidth:2560,pixelHeight:1440,box:{x:.8,y:3.2,w:11.75,h:3.5},theme});}
 else{text(slide,'关键结果应由数据计算；详细记录可以按需展开。\n页面主体展示判断，不重复粘贴整段分析。',{x:.9,y:3.7,w:11.6,h:1.5},{fontSize:23},theme);}
 const labels=cash.rows.map(r=>String(r.month));
 slide=base(pptx,{id:'smoke.tco',title:'TCO：比较相同范围内的累计现金支出',subtitle:'纯测试单位；数值由随包现金模型计算，不是报价',page:'03',theme,disclosure:'Test fixture only. No customer prices, expected savings, or business-case claims.'});
 lineChart(pptx,slide,{labels,series:[{name:'现状累计现金支出',values:cash.rows.map(r=>Number(r.cumulative_current)),color:theme.muted},{name:'本方案累计现金支出',values:cash.rows.map(r=>Number(r.cumulative_proposed)),color:theme.accent}],box:{x:.8,y:1.8,w:11.7,h:4.9},xTitle:'月（测试周期）',yTitle:'测试单位',theme});
 slide=base(pptx,{id:'smoke.cash-return',title:'同一份底账，验证新增支出与现金节约',subtitle:'净现金收益 = 现金节约 − 项目新增支出',page:'04',theme,disclosure:'Data-driven native chart. Staff capacity and risk valuation are not added to cash savings.'});
 lineChart(pptx,slide,{labels,series:[{name:'累计项目新增现金支出',values:cash.rows.map(r=>Number(r.cumulative_added)),color:theme.accent},{name:'累计现金节约',values:cash.rows.map(r=>Number(r.cumulative_savings)),color:theme.secondary}],box:{x:.8,y:1.8,w:11.7,h:4.9},xTitle:'月（测试周期）',yTitle:'测试单位',theme});
 fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});await pptx.writeFile({fileName:out});console.log(out);
}
main().catch(e=>{console.error(e.message);process.exitCode=2;});
