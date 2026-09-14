const assert=require('node:assert/strict');
const {serve}=require('../skills/deck/components/ui/serve.cjs');
(async()=>{const s=await serve(0);try{
 const base=`http://127.0.0.1:${s.address().port}`;
 assert.equal((await fetch(base+'/')).status,200);
 assert.equal((await fetch(base+'/fixture.js')).status,200);
 assert.equal((await fetch(base+'/capture.cjs')).status,404);
 assert.equal((await fetch(base+'/%2e%2e/README.md')).status,404);
 assert.equal((await fetch(base+'/',{method:'POST'})).status,404);
 assert.equal(s.address().address,'127.0.0.1');console.log('6 loopback server assertions passed.');
}finally{await new Promise(r=>s.close(r));}})().catch(e=>{console.error(e);process.exitCode=2;});
