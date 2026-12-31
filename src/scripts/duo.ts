import type { fold as Fold } from './fold';
import { bitmap, context } from './gl';

const MOST = 3.7e6; // pixels to draw while it moves. At rest a picture takes over
const KEEP = 6000; // ms the parts are kept at rest, in case somebody turns it round right away
const COVER = 140; // ms until the model has covered the picture, a little more than its fade in Duo.astro
const FOLDING = 1.35; // it folds a little faster than it opens
const calm = matchMedia('(prefers-reduced-motion: reduce)');

/** The box of an element as it is painted: on whole pixels of the screen. */
function snapped(element: Element) {
  const box = element.getBoundingClientRect(), [left, top, right, bottom] = [box.left, box.top, box.right, box.bottom].map((v) => Math.round(v * devicePixelRatio) / devicePixelRatio);
  return { left, top, width: right - left, height: bottom - top };
}

/** Unfolds the phone once, when most of it is in view, and lets the button fold and unfold it. */
export function duo(stage: HTMLElement, button: HTMLButtonElement) {
  type Parts = { kit: typeof import('./fold'); scene: Awaited<ReturnType<typeof Fold>>; canvas: HTMLCanvasElement; gl: WebGL2RenderingContext };
  const still = stage.querySelector('img')!; let shut: HTMLImageElement | undefined; // the pictures: open, and closed
  let parts: Parts | undefined, making: Promise<boolean> | undefined, turn = 0; // turn: which try this is, so a late one knows it is late
  let played = false, open = false, share = 0, whole = 0; // share of the phone in the window, and share of the window it fills
  let at = 0, speed = 0, frame = 0, before = 0, later = 0, covered = 0;

  const say = () => { button.textContent = open ? 'Fold it up again' : 'Open it up'; still.ariaHidden = String(!open); if (shut) shut.ariaHidden = String(open); };
  /** The model over the picture it starts from, which leaves once it is covered. Or the picture of where it has come to. */
  const show = (live: boolean) => {
    clearTimeout(covered); stage.classList.remove('wait'); stage.classList.toggle('live', live);
    if (live) covered = window.setTimeout(() => stage.classList.add('bare'), COVER); else { stage.classList.toggle('shut', !open); stage.classList.remove('bare'); }
  };

  function draw() {
    if (!parts || !shut) return;
    const { kit, scene, canvas } = parts, here = snapped(canvas);
    const dots = Math.min(3, devicePixelRatio, Math.sqrt(MOST / (here.width * here.height))), width = Math.round(here.width * dots), height = Math.round(here.height * dots);
    if (canvas.width !== width || canvas.height !== height) Object.assign(canvas, { width, height });
    // measured on the two pictures, so the first moment lies exactly on the closed one and the last on the open one
    const pose = kit.pose(at), place = (picture: Element, on: typeof kit.OPEN) => { const box = snapped(picture), across = box.width / on.width, down = box.height / on.height; return [across, down, box.left - here.left + on.x * across, box.top - here.top + on.y * down]; };
    const a = place(shut, kit.CLOSED), b = place(still, kit.OPEN), [across, down, x, y] = a.map((v, i) => v + (b[i] - v) * pose.pull);
    scene.draw(pose, x / across, y / down, here.width / across, here.height / down);
  }

  function release() {
    clearTimeout(later); cancelAnimationFrame(frame); frame = 0; turn++;
    if (parts) { const { scene, canvas, gl } = parts; parts = undefined; scene.free(); gl.getExtension('WEBGL_lose_context')?.loseContext(); canvas.remove(); }
    making = undefined;
  }
  /** Whatever happens, this is how it ends: a picture, of the open phone unless somebody has folded it. */
  function finish(folded = false) { played = true; open = !folded; show(false); say(); release(); button.classList.add('on'); }

  /** Gets everything and draws the first moment out of sight. False when it was given up meanwhile, an error when it can't be done. */
  function make() {
    return (making ??= (async () => {
      const mine = ++turn, canvas = document.createElement('canvas');
      canvas.setAttribute('aria-hidden', 'true');
      stage.append(canvas);
      const gl = context(canvas, true), late = () => mine !== turn;
      try {
        if (!gl) throw new Error('no WebGL 2');
        if (!shut) { stage.append(stage.querySelector('template')!.content.cloneNode(true)); shut = stage.querySelector<HTMLImageElement>('.closed img')!; say(); }
        for (const picture of [still, shut]) { picture.loading = 'eager'; picture.decoding = 'sync'; }
        const [kit, inside, outer] = await Promise.all([import('./fold'), bitmap(still), bitmap(shut)]);
        const scene = await kit.fold(gl, { open: inside, outer });
        if (late()) throw new Error('given up');
        parts = { kit, scene, canvas, gl };
        canvas.addEventListener('webglcontextlost', () => { if (parts?.canvas === canvas) finish(!open); });
        draw(); // also makes the graphics driver finish its part before anything moves
        return true;
      } catch (error) {
        gl?.getExtension('WEBGL_lose_context')?.loseContext();
        canvas.remove();
        if (late()) return false;
        making = undefined;
        throw error;
      }
    })());
  }

  function rest() {
    frame = 0; speed = 0; show(false);
    later = window.setTimeout(release, KEEP);
    button.classList.add('on');
  }
  const step = (now: number) => {
    const gone = Math.min(now - before, 40), last = parts!.kit.SECONDS; // after a pause it goes on where it was
    before = now;
    speed += ((open ? 1 : -FOLDING) - speed) * (1 - Math.exp(-gone / 70));
    at = Math.min(last, Math.max(0, at + (speed * gone) / 1000));
    draw();
    if (at === (open ? last : 0)) rest(); else frame = requestAnimationFrame(step);
  };
  function run() {
    clearTimeout(later);
    if (frame || !parts) return;
    draw(); show(true);
    before = performance.now(); frame = requestAnimationFrame(step);
  }

  const first = () => { if (!played && parts && !document.hidden && (share > 0.88 || whole > 0.7)) { played = true; open = true; say(); run(); } };
  const prepare = () => {
    if (played || making) return;
    make().then((ready) => {
      if (!ready) return;
      if (share > 0 && !stage.classList.contains('wait')) { at = parts!.kit.SECONDS; open = played = true; say(); rest(); return; } // too late: the open one is already in view
      show(false); first();
    }).catch(stop);
  };
  const watch = [
    new IntersectionObserver((entries) => { if (entries[entries.length - 1].isIntersecting) prepare(); else if (!played) release(); else if (parts) finish(!open); }, { rootMargin: '150% 0px' }),
    new IntersectionObserver((entries) => {
      const entry = entries[entries.length - 1];
      share = entry.intersectionRect.height / entry.boundingClientRect.height; whole = entry.intersectionRect.height / innerHeight; // heights only: on phones a part of the width is always off the screen
      if (!share && played) { if (parts || making) finish(!open); } else first();
    }, { threshold: Array.from({ length: 41 }, (_, i) => i / 40) }),
  ];

  button.addEventListener('click', async () => {
    clearTimeout(later);
    open = !open; say();
    if (!parts) {
      const from = open ? 0 : 1;
      try { if (!(await make())) return; } catch { stop(); return; }
      if (!frame) at = from * parts!.kit.SECONDS;
    }
    run();
  });
  const early = () => { if (played && !making && !calm.matches) make().then((ready) => { if (ready && !frame) { at = open ? parts!.kit.SECONDS : 0; clearTimeout(later); later = window.setTimeout(release, KEEP); } }, () => {}); };
  for (const sign of ['pointerenter', 'focus']) button.addEventListener(sign, early);
  document.addEventListener('visibilitychange', first);

  function stop() { finish(); button.classList.remove('on'); watch.forEach((observer) => observer.disconnect()); document.removeEventListener('visibilitychange', first); }
  calm.addEventListener('change', () => { if (calm.matches) stop(); });
  watch.forEach((observer) => observer.observe(stage));
}
