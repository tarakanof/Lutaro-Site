/**
 * Looks at one page the way docs/design-guide.md asks for, before a change is done. Needs Chrome and nothing else.
 *
 *   npm run build && npm run preview          (in another terminal; it prints the address)
 *   node scripts/look.mjs http://localhost:4321/support/             measures
 *   node scripts/look.mjs http://localhost:4321/support/ <folder>    takes pictures at 390 and 1512, light and dark
 *
 * Measuring says at which widths the page scrolls sideways or text runs out of its table cell, how heavy it is on a phone and on a laptop once it is scrolled to
 * the end (text counted as gzip), how far things jumped, and how even the frames were with the processor slowed down four times.
 * Do nothing else on the computer meanwhile. CHROME names another browser of the same family.
 */
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';

const [url, folder] = process.argv.slice(2);
if (!url) { console.error('usage: node scripts/look.mjs <address> [folder for pictures instead of measuring]'); process.exit(2); }
const WIDTHS = [320, 360, 390, 430, 600, 700, 701, 768, 1000, 1001, 1024, 1239, 1240, 1280, 1512, 1920, 2560];
const VIEWS = { phone: { width: 390, height: 844, deviceScaleFactor: 3, mobile: true }, laptop: { width: 1512, height: 860, deviceScaleFactor: 2, mobile: false } };
const PART = 6000; // how much of a long page goes into one picture. Chrome repeats itself in pictures of more than 16384 pixels
const chrome = process.env.CHROME ?? (process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : 'google-chrome');
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

const profile = mkdtempSync(join(tmpdir(), 'look-'));
const browser = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars', '--no-first-run', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const address = await new Promise((done, fail) => {
  let said = '';
  browser.stderr.on('data', (part) => { said += part; const found = said.match(/ws:\/\/\S+/); if (found) done(found[0]); });
  browser.on('error', fail);
  browser.on('exit', () => fail(new Error(`Chrome did not start: ${said}`)));
});
const socket = new WebSocket(address);
await new Promise((done) => socket.addEventListener('open', done, { once: true }));
let last = 0;
const asked = new Map(), heard = new Set();
socket.addEventListener('message', ({ data }) => {
  const { id, result, error, method, params, sessionId } = JSON.parse(data);
  if (id) { const { done, fail } = asked.get(id); asked.delete(id); if (error) fail(new Error(error.message)); else done(result); return; }
  for (const listen of heard) listen(sessionId, method, params);
});
const ask = (method, params = {}, sessionId) => new Promise((done, fail) => { asked.set(++last, { done, fail }); socket.send(JSON.stringify({ id: last, method, params, sessionId })); });

/** A tab of its own, with an empty cache. */
async function tab(view, scheme = 'light') {
  const { browserContextId } = await ask('Target.createBrowserContext');
  const { targetId } = await ask('Target.createTarget', { url: 'about:blank', browserContextId });
  const { sessionId } = await ask('Target.attachToTarget', { targetId, flatten: true });
  const say = (method, params) => ask(method, params, sessionId);
  const run = async (expression) => {
    const { result, exceptionDetails } = await say('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
    return result.value;
  };
  const files = [], kinds = new Map();
  let loaded = () => {};
  heard.add((from, method, params) => {
    if (from !== sessionId) return;
    if (method === 'Page.loadEventFired') loaded();
    if (method === 'Network.responseReceived') kinds.set(params.requestId, params.response);
    if (method === 'Network.loadingFinished') files.push({ id: params.requestId, bytes: params.encodedDataLength });
  });
  await Promise.all([say('Page.enable'), say('Network.enable'), say('Emulation.setDeviceMetricsOverride', view), say('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })]);
  await say('Page.addScriptToEvaluateOnNewDocument', { source: `window.jumped = 0; new PerformanceObserver((list) => { for (const e of list.getEntries()) if (!e.hadRecentInput) jumped += e.value; }).observe({ type: 'layout-shift', buffered: true });` });
  const ready = new Promise((done) => { loaded = done; });
  const { errorText } = await say('Page.navigate', { url });
  if (errorText) throw new Error(`${url}: ${errorText}`);
  await ready;
  await wait(600);
  const weight = async () => {
    let sum = 0;
    for (const { id, bytes } of files) {
      const { mimeType = '', headers = {} } = kinds.get(id) ?? {};
      const plain = /text|javascript|json|xml|svg/.test(mimeType) && !Object.keys(headers).some((name) => name.toLowerCase() === 'content-encoding');
      const body = plain && await say('Network.getResponseBody', { requestId: id }).catch(() => null);
      sum += body ? gzipSync(Buffer.from(body.body, body.base64Encoded ? 'base64' : 'utf8')).length : bytes;
    }
    return sum;
  };
  return { say, run, weight, close: () => ask('Target.closeTarget', { targetId }) };
}
/** Scrolls to the end, `by` parts of the window in every frame, and gives the time every frame took. */
const scroll = (by) => `new Promise((done) => { const times = []; let before = 0; const step = (now) => { if (before) times.push(now - before); before = now;
  const y = scrollY; scrollBy({ top: innerHeight / ${by}, behavior: 'instant' }); if (scrollY > y + .5) requestAnimationFrame(step); else done(times); }; requestAnimationFrame(step); })`;
/** Waits for every picture, also those the quick scroll passed too fast. */
const ALL = `Promise.race([new Promise((done) => setTimeout(done, 8000)), Promise.all([...document.images].map((image) => { image.loading = 'eager'; return image.decode().catch(() => {}); }))]).then(() => {})`;
const QUICK = scroll(8), STEADY = scroll(30); // the quick one brings in what loads late

/** The table cells whose text comes closer than 4 pixels to the next cell, or leaves the table. */
const TOUCH = `[...document.querySelectorAll('td, th')].filter((cell) => {
  const range = document.createRange(), box = cell.getBoundingClientRect(); range.selectNodeContents(cell);
  const right = Math.max(0, ...[...range.getClientRects()].map((part) => part.right));
  return box.width > 1 && getComputedStyle(cell).display === 'table-cell' && right > box.right - (cell.nextElementSibling ? 4 : -1);
}).map((cell) => cell.textContent.trim().slice(0, 40))`;

async function measure() {
  const page = await tab({ width: 1512, height: 900, deviceScaleFactor: 1, mobile: false });
  const wide = [], touch = new Set();
  for (const width of WIDTHS) {
    await page.say('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false });
    await wait(80);
    const over = await page.run('document.documentElement.scrollWidth - document.documentElement.clientWidth');
    if (over > 0) wide.push(`${width} (${over} px)`);
    for (const text of await page.run(TOUCH)) touch.add(`${text} (${width})`);
  }
  await page.close();
  if (wide.length || touch.size) process.exitCode = 1;
  console.log(`side scroll: ${wide.length ? wide.join(', ') : `none, ${WIDTHS.length} widths from ${WIDTHS[0]} to ${WIDTHS.at(-1)}`}`);
  console.log(`tables: ${touch.size ? `text runs out of its cell: ${[...touch].join(', ')}` : 'all text stays in its cell'}`);

  for (const [name, view] of Object.entries(VIEWS)) {
    const page = await tab(view);
    const jumped = await page.run('jumped');
    await page.run(QUICK);
    await wait(1500);
    const weight = await page.weight();
    await page.run(`scrollTo({ top: 0, behavior: 'instant' })`);
    await page.say('Emulation.setCPUThrottlingRate', { rate: 4 });
    await wait(400);
    const times = (await page.run(STEADY)).sort((a, b) => a - b);
    const worst = times.length ? `${times[times.length >> 1].toFixed(1)} ms in the middle, ${times.at(-1).toFixed(1)} ms at worst` : 'the page does not scroll';
    console.log(`${name}, ${view.width} at ${view.deviceScaleFactor}x: ${Math.round(weight / 1024)} KB, jumped ${jumped.toFixed(4)} while loading, frames ${worst}`);
    await page.close();
  }
}

async function pictures() {
  mkdirSync(folder, { recursive: true });
  const about = new URL(url).pathname.replaceAll('/', '-').replace(/^-|-$/g, '') || 'home';
  for (const [name, view] of Object.entries(VIEWS)) for (const scheme of ['light', 'dark']) {
    const page = await tab({ ...view, deviceScaleFactor: name === 'phone' ? 2 : 1 }, scheme);
    await page.run(QUICK);
    await page.run(ALL);
    await page.run(`scrollTo({ top: 0, behavior: 'instant' })`);
    await wait(300);
    const { cssContentSize } = await page.say('Page.getLayoutMetrics');
    const height = Math.ceil(cssContentSize.height), parts = Math.ceil(height / PART);
    for (let i = 0; i < parts; i++) {
      const { data } = await page.say('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: i * PART, width: view.width, height: Math.min(PART, height - i * PART), scale: 1 } });
      const file = join(folder, `${about}-${view.width}-${scheme}${parts > 1 ? `-${i + 1}` : ''}.png`);
      writeFileSync(file, Buffer.from(data, 'base64'));
      console.log(file);
    }
    await page.close();
  }
}

try {
  await (folder ? pictures() : measure());
} finally {
  socket.close();
  browser.removeAllListeners('exit');
  const gone = new Promise((done) => browser.once('exit', done));
  const running = () => browser.exitCode === null && browser.signalCode === null;
  if (running()) browser.kill();
  if (running()) await Promise.race([gone, wait(3000)]);
  if (running()) { browser.kill('SIGKILL'); await Promise.race([gone, wait(1000)]); }
  rmSync(profile, { recursive: true, force: true, maxRetries: 5 });
}
process.exit(); // Chrome's helpers may still hold a pipe open
