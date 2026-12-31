/** Works the keyboard of the small computer, see Viewer.astro. Everything is a class on the stage; the pictures and their moves are CSS. */
const wait = (ms: number) => new Promise<void>((done) => setTimeout(done, ms));
/** Keys that bring up a look of their own. */
const LOOKS: Record<string, number> = { KeyC: 0, KeyB: 1, KeyM: 2 };
/** name -> the picture that shows it pushed, its top in the frame, and its place in that picture, both as four corners in percent */
type Keys = Record<string, [number, number[], number[]?]>;

export function viewer(stage: HTMLElement) {
  const board = stage.querySelector<HTMLButtonElement>('.board')!, now = stage.querySelector<HTMLElement>('.now')!, looks: string[] = JSON.parse(now.dataset.looks!);
  const still = matchMedia('(prefers-reduced-motion: reduce)'), small = matchMedia('(max-width: 700px)'), on = (name: string, yes: boolean) => stage.classList.toggle(name, yes);
  const pictures = (...names: string[]) => [...stage.querySelectorAll<HTMLImageElement>(names.map((name) => `.${name} img`).join())].map((image) => image.decode().catch(() => {}));
  const fill = (held: HTMLTemplateElement, into: Element) => {
    into.append(held.content);
    into.querySelectorAll('img').forEach((image) => (image.loading = 'eager'));
  };

  // ---- the keys that are down
  const down = new Map<string, number>(); // since when
  let keys: Keys | undefined, asked = false;
  const draw = () => {
    on('push', down.has('Space'));
    stage.querySelectorAll<HTMLElement>('.keys > *').forEach((picture, n) => {
      const spots = [...down.keys()].flatMap((name) => (keys?.[name]?.[0] === n ? [keys[name][2]!] : []));
      picture.classList.toggle('on', spots.length > 0);
      // one outline around all of them; the lines from one to the next enclose nothing
      if (spots.length) picture.style.clipPath = `polygon(0 0,${spots.map((p) => `${[0, 2, 4, 6, 0].map((i) => `${p[i]}% ${p[i + 1]}%`)},0 0`)})`;
    });
  };
  const press = (name: string) => { down.set(name, performance.now()); draw(); };
  /** Up again, but a quick tap can still be seen. */
  const release = async (name: string) => {
    const since = down.get(name);
    if (since === undefined) return;
    await wait(130 - (performance.now() - since));
    if (down.get(name) === since) { down.delete(name); draw(); }
  };
  const tap = (name: string) => { press(name); void release(name); };
  /** The single keys join on wide screens, before somebody gets to them. */
  const fetchKeys = async () => {
    if (asked || small.matches) return;
    asked = true;
    fill(stage.querySelector<HTMLTemplateElement>('.keys-held')!, stage.querySelector('.keys')!);
    keys = (await import('../assets/home/viewer-keys.json')).default as unknown as Keys;
    void pictures('keys');
  };

  // ---- the looks
  let look = 0, busy = false, queued: number | undefined, fetched = false, hurry: (() => void) | undefined;
  /** The other looks join when somebody reaches for the keyboard. */
  const fetchRest = () => {
    if (fetched) return;
    fetched = true;
    fill(stage.querySelector('.cards-held')!, stage.querySelector('.more')!);
    fill(stage.querySelector('.slides-held')!, stage.querySelector('.slot')!);
  };
  const ready = (n: number) => Promise.race([wait(4000), Promise.all(pictures(`c${n}`, `s${n}`))]);
  const light = async () => {
    hurry = undefined;
    on('strike', true);
    on('dark', false);
    await wait(460);
    on('strike', false);
  };
  const done = () => {
    busy = false;
    const n = queued;
    queued = undefined;
    if (n !== undefined && n !== look) void show(n);
  };
  const show = async (n: number) => {
    busy = true;
    fetchRest();
    look = n;
    const coming = ready(n);
    if (still.matches) { await coming; stage.dataset.look = String(n); } else {
      on('dark', true);
      await wait(120);
      on('empty', true);
      await Promise.all([wait(260), coming]);
      stage.dataset.look = String(n);
      await wait(30);
      on('empty', false);
      await wait(330);
      await light();
    }
    now.textContent = looks[n];
    done();
  };

  // The first look comes up by itself, or with the first press, whenever that is. When it has just started by itself, the first press
  // of the space bar still means that look, and only another press is for the next one.
  let first: ((n?: number) => void) | undefined;
  const next = () => {
    if (first) first(0);
    else if (hurry) hurry();
    else if (busy) queued ??= (look + 1) % looks.length; // one more press while it works counts
    else void show((look + 1) % looks.length);
  };
  const go = (n: number) => {
    if (first) first(n);
    else if (hurry && n === look) hurry();
    else if (busy) queued = n;
    else if (n !== look) void show(n);
  };
  const act = (name: string) => { if (name === 'Space') next(); else if (name in LOOKS) go(LOOKS[name]); };

  // ---- hands: a finger or a mouse on the picture, or the visitor's own keyboard while this one has the focus
  board.hidden = false;
  /** The key at this point. A phone's keys are too small for a finger, so there it is always the space bar. */
  const at = (x: number, y: number) => {
    if (small.matches || !keys) return 'Space';
    const box = stage.getBoundingClientRect(), px = ((x - box.left) / box.width) * 100, py = ((y - box.top) / box.height) * 100;
    return Object.keys(keys).find((name) => {
      const p = keys![name][1];
      return [0, 2, 4, 6].every((i) => { const j = (i + 2) % 8; return (p[j] - p[i]) * (py - p[i + 1]) >= (p[j + 1] - p[i + 1]) * (px - p[i]); });
    });
  };
  let held: string | undefined, handled = false;
  const letGo = () => { if (held) void release(held); held = undefined; };
  board.addEventListener('pointerdown', (event) => {
    handled = event.pointerType !== 'touch'; // a finger may be about to scroll: its tap is a click
    if (!handled || event.button !== 0) return;
    held = at(event.clientX, event.clientY);
    if (held) { press(held); act(held); }
  });
  for (const end of ['pointerup', 'pointercancel', 'pointerleave']) board.addEventListener(end, letGo);
  board.addEventListener('pointermove', (event) => { board.style.cursor = at(event.clientX, event.clientY) ? '' : 'default'; });
  board.addEventListener('click', (event) => {
    board.focus({ preventScroll: true }); // from here on the visitor's own keyboard works too
    if (handled && event.detail) { handled = false; return; }
    // no detail, or a finger in the exact middle: a screen reader pressed the button, not one key
    const box = board.getBoundingClientRect(), middle = Math.hypot(event.clientX - box.left - box.width / 2, event.clientY - box.top - box.height / 2) < 1;
    const name = event.detail && !middle ? at(event.clientX, event.clientY) : 'Space';
    if (name) { tap(name); act(name); }
  });

  const typed = new Map<string, string>();
  board.addEventListener('keydown', (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey || event.key === 'Tab') return;
    const code = /^[a-z]$/i.test(event.key) ? `Key${event.key.toUpperCase()}` : event.code || (event.key === ' ' ? 'Space' : event.key);
    // Enter works a button, so it does here too
    const does = code === 'Enter' || code === 'NumpadEnter' ? 'Space' : code, name = small.matches && (does === 'Space' || does in LOOKS) ? 'Space' : code === 'NumpadEnter' ? 'Enter' : code;
    if (name !== 'Space' && (small.matches || (keys ? !(name in keys) : does !== 'Space' && !(does in LOOKS)))) return;
    event.preventDefault();
    if (event.repeat) return;
    if (name === 'CapsLock') { tap(name); return; } // some systems only say when it locks
    typed.set(event.code, name);
    press(name);
    act(does);
  });
  board.addEventListener('keyup', (event) => {
    const name = typed.get(event.code);
    if (!name) return;
    event.preventDefault(); // no click on top of it
    typed.delete(event.code);
    void release(name);
  });
  board.addEventListener('blur', () => { typed.clear(); letGo(); for (const name of down.keys()) void release(name); });
  for (const reach of ['pointerenter', 'pointerdown', 'focus']) board.addEventListener(reach, () => { fetchRest(); void fetchKeys(); }, { once: true });
  const soon = new IntersectionObserver((entries) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    soon.disconnect();
    void fetchKeys();
  }, { rootMargin: '50%' });
  soon.observe(stage);

  // it comes up when the computer does, unless that is on the screen already
  const box = stage.getBoundingClientRect();
  if (still.matches || (box.bottom > 0 && box.top < innerHeight)) return;
  on('dark', true);
  on('empty', true);

  // By itself it starts once there is room to see the slide drop in and enough of the glass, so the keyboard may still be out of sight.
  // Where that place is never reached, coming from below for one, it starts when the page rests on the glass or the keyboard.
  const slot = stage.querySelector('.slot')!, glass = stage.querySelector('.more')!;
  let resting = 0;
  const watch = () => {
    clearTimeout(resting);
    const h = innerHeight, s = slot.getBoundingClientRect(), g = glass.getBoundingClientRect(), k = board.getBoundingClientRect();
    const seen = Math.min(g.bottom, h) - Math.max(g.top, 0), room = h - (g.top - s.top); // room: what a short window can show of the glass below a whole slide
    if (s.top >= 0 && seen > 0 && seen >= Math.min(g.height, room) * .6) first?.();
    else if (seen >= Math.min(g.height, h) * .6 || (k.top >= 0 && k.bottom <= h)) resting = window.setTimeout(() => first?.(), 450);
  };
  const near = new IntersectionObserver((entries) => {
    const here = entries[entries.length - 1].isIntersecting, listen = here ? addEventListener : removeEventListener;
    listen('scroll', watch, { passive: true });
    listen('resize', watch);
    if (here) watch(); else clearTimeout(resting);
  });
  /** With `n` somebody pressed a key for that look. */
  first = async (n) => {
    first = undefined;
    busy = true;
    look = n ?? 0;
    near.disconnect();
    clearTimeout(resting);
    removeEventListener('scroll', watch);
    removeEventListener('resize', watch);
    let pressed = () => {};
    const pressing = new Promise<void>((yes) => { pressed = yes; });
    hurry = () => { hurry = undefined; fetchRest(); pressed(); now.textContent = looks[look]; };
    if (n !== undefined) hurry();
    const own = n !== undefined, come = Promise.all(pictures('base', 'off', 's0'));
    await Promise.all([wait(120), Promise.race([come, wait(3000), pressing.then(() => wait(700))]), look ? ready(look) : undefined]);
    stage.dataset.look = String(look);
    if (look) await wait(30);
    on('empty', false);
    await wait(420);
    if (!own && hurry) tap('Space'); // nobody did, so the key goes down by itself
    if (!own) await wait(110);
    await light();
    done();
  };
  near.observe(stage);
}
