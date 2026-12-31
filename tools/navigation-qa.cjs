const fs=require('node:fs');const assert=require('node:assert/strict');
(async()=>{
 const target=await(await fetch('http://127.0.0.1:9226/json/new',{method:'PUT'})).json();const ws=new WebSocket(target.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r,{once:true}));
 let id=0;const pending=new Map();ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}});
 const send=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending.set(n,m=>m.error?reject(Error(JSON.stringify(m.error))):resolve(m.result));ws.send(JSON.stringify({id:n,method,params}));});
 await send('Page.enable');await send('Page.navigate',{url:'http://127.0.0.1:8015/'});await new Promise(r=>setTimeout(r,600));const results=[];
 for(const width of [320,375,390,430,768,1024,1280,1440,1920,2560]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<500});
  const r=await send('Runtime.evaluate',{expression:`(()=>{const a=Array.from(document.querySelectorAll('.company-nav a'));return{rows:new Set(a.map(e=>Math.round(e.getBoundingClientRect().top))).size,font:getComputedStyle(a[0]).fontSize,heights:a.map(e=>e.getBoundingClientRect().height)}})()`,returnByValue:true});
  assert.equal(r.result.value.rows,1,`Navigation wraps at ${width}`);assert.ok(r.result.value.heights.every(h=>h>=44));results.push({width,...r.result.value});
 }
 fs.writeFileSync('output/qa/navigation-results.json',JSON.stringify(results,null,2));console.log('Navigation stays in one row with at least 44px-high links at all ten widths.');ws.close();await fetch('http://127.0.0.1:9226/json/close/'+target.id);
})().catch(e=>{console.error(e);process.exit(1)});
