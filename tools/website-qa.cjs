// Read-only Chrome DevTools audit. Writes screenshots and measurements locally.
const fs = require('node:fs');
const path = require('node:path');
const widths = JSON.parse(process.env.QA_WIDTHS || '[320,375,390,430,768,1024,1280,1440,1920,2560]');
const base = process.env.QA_BASE || 'http://127.0.0.1:8016';
const phase = process.env.QA_PHASE || 'before';
const routes = JSON.parse(process.env.QA_ROUTES || '["/","/about/","/solutions/","/blog/","/contact/","/privacy-policy/","/products/ed-classmonitor/","/products/ed-classmonitor/login/","/products/ed-classmonitor/dashboard/"]');
const output = path.resolve('output/qa', phase);
fs.mkdirSync(output, { recursive: true });
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
(async () => {
  const target = await (await fetch('http://127.0.0.1:9225/json/new', { method: 'PUT' })).json();
  const socket = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise(resolve => socket.addEventListener('open', resolve, { once: true }));
  let sequence = 0; const pending = new Map(); const exceptions = [];
  socket.addEventListener('message', event => {
    const message = JSON.parse(event.data);
    if (message.method === 'Runtime.exceptionThrown') exceptions.push(message.params.exceptionDetails.text);
    if (pending.has(message.id)) { pending.get(message.id)(message); pending.delete(message.id); }
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++sequence;
    pending.set(id, message => message.error ? reject(Error(JSON.stringify(message.error))) : resolve(message.result));
    socket.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = async expression => {
    const result = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
    if (result.exceptionDetails) throw Error(JSON.stringify(result.exceptionDetails));
    return result.result.value;
  };
  await send('Page.enable'); await send('Runtime.enable'); await send('Network.enable');
  await send('Page.bringToFront');
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  const existing = path.join(output, 'responsive.json');
  const results = fs.existsSync(existing) ? JSON.parse(fs.readFileSync(existing, 'utf8')).results.filter(item => !(routes.includes(item.route) && widths.includes(item.width))) : [];
  for (const route of routes) {
    const slug = route.replace(/^\/+|\/+$/g, '').replaceAll('/', '_') || 'home';
    for (const width of widths) {
      await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 });
      await send('Page.navigate', { url: base + route });
      await delay(500);
      await evaluate(`(async () => {
        document.querySelectorAll('img[src]').forEach(img => { img.loading = 'eager'; });
        for (let top = 0; top < document.documentElement.scrollHeight; top += 700) { scrollTo(0, top); await new Promise(r => setTimeout(r, 20)); }
        await Promise.race([Promise.all(Array.from(document.images).filter(i => i.getAttribute('src')).map(i => i.decode().catch(() => {}))), new Promise(resolve => setTimeout(resolve, 3000))]);
        scrollTo(0, 0);
      })()`);
      await delay(120);
      const details = await evaluate(`(() => {
        const shown = el => !!(el.getClientRects().length && getComputedStyle(el).visibility !== 'hidden');
        const ignored = el => { for (let p = el.parentElement; p; p = p.parentElement) { if (['auto','scroll','hidden','clip'].includes(getComputedStyle(p).overflowX)) return true; } return false; };
        const overflow = Array.from(document.querySelectorAll('main *,header *,footer *')).filter(el => {
          if (!shown(el) || ignored(el)) return false;
          const r = el.getBoundingClientRect(); return r.right > innerWidth + 1 || r.left < -1;
        }).slice(0,15).map(el => ({ tag: el.tagName, class: el.className, text: el.textContent.trim().slice(0,60) }));
        const clipped = Array.from(document.querySelectorAll('h1,h2,h3,p,summary,.button')).filter(el => shown(el) && !el.classList.contains('hub-sr-only') && ['hidden','clip'].includes(getComputedStyle(el).overflow) && el.scrollHeight > el.clientHeight + 2).map(el => el.textContent.trim().slice(0,80));
        return { title: document.title, pageWidth: document.documentElement.scrollWidth, viewport: innerWidth, height: document.documentElement.scrollHeight, overflow, clipped,
          brokenImages: Array.from(document.images).filter(i => shown(i) && i.getAttribute('src') && !i.naturalWidth).map(i => i.src),
          images: performance.getEntriesByType('resource').filter(r => r.initiatorType === 'img').map(r => ({url:r.name,bytes:r.encodedBodySize})) };
      })()`);
      const screenshot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 72, captureBeyondViewport: true, clip: { x: 0, y: 0, width, height: details.height, scale: 1 } });
      fs.writeFileSync(path.join(output, `${slug}-${width}.jpg`), Buffer.from(screenshot.data, 'base64'));
      results.push({ route, width, ...details });
    }
    console.log(phase, route, widths.length, 'screenshots captured');
    fs.writeFileSync(path.join(output, 'responsive.json'), JSON.stringify({ results, exceptions }, null, 2));
  }
  fs.writeFileSync(path.join(output, 'responsive.json'), JSON.stringify({ results, exceptions }, null, 2));
  console.log('Audit complete:', results.length, 'screenshots;', results.filter(r => r.pageWidth > r.width || r.overflow.length || r.clipped.length || r.brokenImages.length).length, 'layouts to inspect.');
  socket.close(); await fetch('http://127.0.0.1:9225/json/close/' + target.id);
})().catch(error => { console.error(error); process.exit(1); });
