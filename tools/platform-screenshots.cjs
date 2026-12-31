const fs = require('node:fs');
(async () => {
  const records = [];
  for (const [name,url] of [['teacher-ade','https://ade.edtechub.org/'],['ed-classmonitor','https://classmonitor.edtechub.org/']]) {
    const target = await (await fetch('http://127.0.0.1:9226/json/new', {method:'PUT'})).json();
    const ws = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise(r=>ws.addEventListener('open',r,{once:true}));
    let id=0;const pending=new Map();ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}});
    const send=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending.set(n,m=>m.error?reject(Error(JSON.stringify(m.error))):resolve(m.result));ws.send(JSON.stringify({id:n,method,params}));});
    await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1440,height:1000,deviceScaleFactor:1,mobile:false});
    await send('Page.navigate',{url});await new Promise(r=>setTimeout(r,7000));
    if(name==='teacher-ade') await new Promise(r=>setTimeout(r,20000));
    if(name==='ed-classmonitor') {
      const link=await send('Runtime.evaluate',{expression:`Array.from(document.links).find(a => /^Login/.test(a.textContent.trim()))?.href`,returnByValue:true});
      if(link.result.value){await send('Page.navigate',{url:link.result.value});await new Promise(r=>setTimeout(r,4000));}
    }
    const check=await send('Runtime.evaluate',{expression:'JSON.stringify({title:document.title,url:location.href,text:document.body.innerText.slice(0,160)})',returnByValue:true});
    const info=JSON.parse(check.result.value);
    if(info.text.includes('Getting your learning space ready')) { records.push({name,...info,capture_status:'Loading screen; not suitable for publication'}); ws.close();await fetch('http://127.0.0.1:9226/json/close/'+target.id);continue; }
    if(!info.title || !info.url.startsWith(url))throw Error('Unexpected platform page: '+JSON.stringify(info));
    const shot=await send('Page.captureScreenshot',{format:'png'});fs.mkdirSync('output/qa/platform-originals',{recursive:true});fs.writeFileSync('output/qa/platform-originals/'+name+'.png',Buffer.from(shot.data,'base64'));
    records.push({name,...info,captured:new Date().toISOString()});
    ws.close();await fetch('http://127.0.0.1:9226/json/close/'+target.id);
  }
  fs.writeFileSync('output/qa/platform-screenshots.json',JSON.stringify(records,null,2));console.log(records);
})().catch(e=>{console.error(e);process.exit(1);});
