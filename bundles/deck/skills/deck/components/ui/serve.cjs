#!/usr/bin/env node
// Loopback-only static server for this directory. No uploads, APIs or credentials.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
function serve(port=0){
 const root=fs.realpathSync(__dirname),allowed=new Set(['/','/index.html','/style.css','/fixture.js','/app.js']);
 const server=http.createServer((req,res)=>{
  let pathname;try{pathname=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname);}catch{res.writeHead(400);res.end();return;}
  if(req.method!=='GET'||!allowed.has(pathname)){res.writeHead(404);res.end('Not found');return;}
  const filename=path.join(root,pathname==='/'?'index.html':pathname.slice(1));
  let resolved;try{resolved=fs.realpathSync(filename);}catch{res.writeHead(404);res.end();return;}
  if(!resolved.startsWith(root+path.sep)){res.writeHead(403);res.end();return;}
  res.writeHead(200,{'Content-Type':filename.endsWith('.css')?'text/css; charset=utf-8':filename.endsWith('.js')?'text/javascript; charset=utf-8':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});
  fs.createReadStream(resolved).pipe(res);
 });
 return new Promise((resolve,reject)=>{server.once('error',reject);server.listen(port,'127.0.0.1',()=>resolve(server));});
}
module.exports={serve};
if(require.main===module){const port=Number(process.argv[2]||5173);serve(port).then(s=>console.log(`http://127.0.0.1:${s.address().port}`)).catch(e=>{console.error(e.message);process.exitCode=2;});}
