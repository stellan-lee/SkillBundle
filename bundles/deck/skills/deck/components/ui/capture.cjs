#!/usr/bin/env node
// Requires Playwright + local Chromium. No browser download or external network requests.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');const {serve}=require('./serve.cjs');
async function main(){
 const output=path.resolve(process.argv[2]||'screenshots');if(fs.existsSync(output))throw new Error('Use a fresh screenshot output directory');fs.mkdirSync(output,{recursive:true});
 const server=await serve(0);const url=`http://127.0.0.1:${server.address().port}`;let browser;
 try{
  browser=await chromium.launch({headless:true,...(process.env.DECK_CHROMIUM?{executablePath:process.env.DECK_CHROMIUM}:{})});
  const context=await browser.newContext({viewport:{width:1280,height:720},deviceScaleFactor:2,locale:'zh-CN',timezoneId:'Asia/Singapore',permissions:['clipboard-read','clipboard-write']});
  await context.route('**/*',route=>new URL(route.request().url()).origin===url?route.continue():route.abort());
  const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(url);await page.waitForFunction(()=>window.DECK_DEMO_READY);await page.evaluate(()=>document.fonts.ready);
  const snapshots=[];
  async function snap(name){const p=path.join(output,name+'.png');await page.screenshot({path:p,animations:'disabled'});snapshots.push({state:name,path:name+'.png',sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')});}
  await snap('weekly-review');await page.getByRole('button',{name:'查看 A 的发生时段',exact:true}).click();
  if(await page.locator('#main').getAttribute('data-state')!=='time')throw new Error('Time drilldown failed');
  await snap('time-analysis');await page.getByRole('button',{name:'查看这 8 次记录',exact:true}).click();
  if(!await page.locator('#evidence').isVisible())throw new Error('Evidence dialog failed');
  await page.getByRole('button',{name:'关闭依据'}).click();
  await page.locator('#workspace').getByRole('button',{name:'比较处理前后',exact:true}).click();await snap('before-after');
  await page.locator('#workspace').getByRole('button',{name:'生成摘要',exact:true}).click();
  await page.getByRole('textbox',{name:'主要发现',exact:true}).fill('已编辑的本地测试摘要。');
  await page.locator('#copy-summary').click();
  await page.waitForFunction(()=>document.querySelector('#copy-summary').textContent!=='复制摘要');
  if(await page.locator('#copy-summary').textContent()!=='已复制')throw new Error('Clipboard copy failed');
  const copied=await page.evaluate(()=>navigator.clipboard.readText());if(!copied.includes('已编辑的本地测试摘要'))throw new Error('Copied text mismatch');
  await page.getByRole('button',{name:'查看依据',exact:true}).first().click();await snap('summary-evidence');
  if(errors.length)throw new Error('Browser errors: '+errors.join('; '));
  fs.writeFileSync(path.join(output,'capture.json'),JSON.stringify({status:'pass',prototype:'deterministic local mock, no model',viewport:{width:1280,height:720},deviceScaleFactor:2,fixture_sha256:crypto.createHash('sha256').update(fs.readFileSync(path.join(__dirname,'fixture.js'))).digest('hex'),tested:['overview','time drilldown','evidence open/close','before-after','summary edit','clipboard copy'],snapshots},null,2));
  console.log(output);
 }finally{if(browser)await browser.close();await new Promise(r=>server.close(r));}
}
main().catch(e=>{console.error(e.message);process.exitCode=2;});
