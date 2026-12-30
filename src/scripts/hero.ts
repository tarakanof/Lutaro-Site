/** Runs the hero's flight: loads its parts once the page has painted, then lets the slides follow the scroll position. */
import type { Numbers, Pictures } from './flight';

type Parts = Record<'desktop' | 'mobile', { numbers: string; pictures: Record<keyof Pictures, string[]> }>;
const canvas = document.querySelector<HTMLCanvasElement>('canvas.flight')!;
const parts: Parts = JSON.parse(canvas.dataset.parts!);
const phone = matchMedia('(max-width: 700px)'), calm = matchMedia('(prefers-reduced-motion: reduce)');
const RUN = { desktop: 0.33, mobile: 0.86 }; // how far to scroll for the whole flight, in widths of the window
const LAG = 45; // ms: the slides follow the page softly, so the notches of a wheel don't show
const MOST = 5.5e6; // pixels to draw at most

/** The browser picks format and size, as it does for any picture on the page. */
async function fetchPicture(sets: string[], width: number) {
  const picture = document.createElement('picture'), img = new Image();
  const types = ['image/avif', 'image/webp'];
  if (sets.length > 1) sets.forEach((set, i) => picture.append(Object.assign(document.createElement('source'), { type: types[i], srcset: set, sizes: `${width}px` })));
  picture.append(img);
  img.fetchPriority = 'low';
  if (sets.length === 1) img.src = sets[0];
  await img.decode().catch(() => new Promise((done, fail) => { if (img.complete && img.naturalWidth) done(0); else { img.onload = done; img.onerror = fail; } }));
  return createImageBitmap(img, { premultiplyAlpha: 'none' });
}

let run = 0;
let stop = () => {};
async function start() {
  stop();
  canvas.classList.remove('on');
  const mine = ++run;
  if (calm.matches) return;
  const view = phone.matches ? 'mobile' : 'desktop', { numbers, pictures } = parts[view];
  const { context, flight } = await import('./flight'), gl = context(canvas);
  if (!gl) return;
  const data: Numbers = await (await fetch(numbers)).json();
  const [left, top, right, bottom] = data.box;
  Object.assign(canvas.style, { left: `${left * 100}%`, top: `${top * 100}%`, width: `${(right - left) * 100}%`, height: `${(bottom - top) * 100}%` });
  const names = Object.keys(pictures) as (keyof Pictures)[];
  const loaded = await Promise.all(names.map((name) => fetchPicture(pictures[name], canvas.clientWidth)));
  if (mine !== run) return;
  const scene = flight(gl, data, Object.fromEntries(names.map((name, i) => [name, loaded[i]])) as Pictures);

  let shown = -1, before = 0, frame = 0, fade: [number, number] = [0, 0];
  const target = () => Math.min(1, Math.max(0, scrollY / (innerWidth * RUN[view])));
  const step = (now: number) => {
    const goal = target(), gap = goal - shown;
    shown = Math.abs(gap) < 0.0004 ? goal : shown + gap * (1 - Math.exp(-Math.min(now - before, 50) / LAG));
    before = now;
    scene.draw(shown, fade);
    frame = shown === goal ? 0 : requestAnimationFrame(step);
  };
  const wake = () => {
    if (frame || target() === shown) return;
    before = performance.now() - 8;
    frame = requestAnimationFrame(step);
  };
  const size = () => {
    const dots = Math.min(devicePixelRatio, 3, Math.sqrt(MOST / (canvas.clientWidth * canvas.clientHeight)));
    canvas.width = Math.round(canvas.clientWidth * dots);
    canvas.height = Math.round(canvas.clientHeight * dots);
    const style = getComputedStyle(canvas);
    fade = [Number(style.getPropertyValue('--fade-from')), Number(style.getPropertyValue('--fade-to'))];
    shown = target();
    scene.draw(shown, fade);
  };
  const watch = new ResizeObserver(size);
  watch.observe(canvas);
  size();
  addEventListener('scroll', wake, { passive: true });
  stop = () => { cancelAnimationFrame(frame); watch.disconnect(); removeEventListener('scroll', wake); scene.free(); };
  requestAnimationFrame(() => { if (mine === run) canvas.classList.add('on'); });
}
const again = () => { start().catch(() => canvas.classList.remove('on')); }; // whatever fails, the still picture stays

canvas.addEventListener('webglcontextlost', (event) => { event.preventDefault(); stop(); stop = () => {}; run++; canvas.classList.remove('on'); });
canvas.addEventListener('webglcontextrestored', again);
phone.addEventListener('change', again);
calm.addEventListener('change', again);
if (document.readyState === 'complete') again();
else addEventListener('load', again, { once: true });
