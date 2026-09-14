const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
// Offline DOM/visual test, not a full HTTP+clipboard test.
const root=path.resolve(__dirname,'../skills/deck/components/ui');
(async()=>{
 const out=path.resolve(process.argv[2]||'.test-output/ui-offline');if(fs.existsSync(out))throw new Error('Use a fresh output directory');fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({headless:true,...(process.env.DECK_CHROMIUM?{executablePath:process.env.DECK_CHROMIUM}:{})});
 try{
  const context=await browser.newContext({viewport:{width:1280,height:720},deviceScaleFactor:2,locale:'zh-CN'});
  const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  let html=fs.readFileSync(path.join(root,'index.html'),'utf8').replace('<link rel="stylesheet" href="style.css">','').replace(/<script src="[^"]+"><\/script>/g,'');
  await page.setContent(html);await page.addStyleTag({content:fs.readFileSync(path.join(root,'style.css'),'utf8')});
  await page.addScriptTag({content:fs.readFileSync(path.join(root,'fixture.js'),'utf8')});await page.addScriptTag({content:fs.readFileSync(path.join(root,'app.js'),'utf8')});
  await page.waitForFunction(()=>window.DECK_DEMO_READY);await page.evaluate(()=>document.fonts.ready);
  const screenshots=[];
  async function snap(name){await page.screenshot({path:path.join(out,name+'.png')});screenshots.push(name);}
  await snap('overview');await page.getByRole('button',{name:'查看 A 的发生时段',exact:true}).click();
  if(await page.locator('#main').getAttribute('data-state')!=='time')throw new Error('Time did not switch');
  await snap('time');await page.getByRole('button',{name:'查看这 8 次记录',exact:true}).click();
  if(!await page.locator('#evidence').isVisible())throw new Error('Evidence not visible');
  await page.getByRole('button',{name:'关闭依据'}).click();
  await page.locator('#workspace').getByRole('button',{name:'比较处理前后',exact:true}).click();await snap('before-after');
  await page.locator('#workspace').getByRole('button',{name:'生成摘要',exact:true}).click();
  const text=await page.getByRole('textbox',{name:'主要发现',exact:true}).inputValue();
  await page.getByRole('textbox',{name:'主要发现',exact:true}).fill(text+' 用户编辑测试。');
  await page.getByRole('button',{name:'周度复盘',exact:true}).click();await page.getByRole('button',{name:'管理摘要',exact:true}).click();
  if(!(await page.getByRole('textbox',{name:'主要发现',exact:true}).inputValue()).includes('用户编辑测试'))throw new Error('Draft not retained');
  await page.locator('#copy-summary').click();
  const clipboard=await page.locator('#copy-summary').textContent();
  if(clipboard!=='复制未完成，请手动选择正文')throw new Error('Expected secure-context fallback in offline harness');
  // Restore coherent reference text for visual inspection; edit behavior was exercised above.
  await page.getByRole('textbox',{name:'主要发现',exact:true}).fill(text);
  await snap('summary');await page.getByRole('button',{name:'查看依据',exact:true}).first().click();await snap('summary-evidence');
  if(errors.length)throw new Error(errors.join(';'));
  const overflow=await page.evaluate(()=>({horizontal:document.documentElement.scrollWidth>window.innerWidth,vertical:document.documentElement.scrollHeight>window.innerHeight}));
  fs.writeFileSync(path.join(out,'test.json'),JSON.stringify({status:'pass',harness:'offline setContent due Chromium local-URL policy',tested:['overview','time drilldown','evidence open/close','before-after','summary editing','draft state retention','clipboard-unavailable fallback'],not_tested:['successful secure-context clipboard','capture.cjs HTTP navigation under this managed browser'],screenshots,overflow},null,2));
  console.log(JSON.stringify({status:'pass',screenshots,overflow}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=2;});
