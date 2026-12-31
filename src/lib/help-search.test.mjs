import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import test from 'node:test';
import { menuHtml, remarkHelp } from './help-markdown.mjs';
import { marks, meant, near, normalize, prepare, search, sectionsOf, snippet, words } from './help-search.mjs';

// The real pages, read the way the build reads them, so these tests say what a visitor finds.
const DIR = new URL('../content/help/', import.meta.url);
const list = (value) => [...value.matchAll(/"([^"]*)"|([^,[\]]+)/g)].map((m) => (m[1] ?? m[2]).trim()).filter(Boolean);
const pages = readdirSync(DIR)
  .filter((file) => file.endsWith('.md') && file !== 'README.md')
  .map((file) => {
    const [, front, body] = readFileSync(new URL(file, DIR), 'utf8').match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
    const field = (name) => front.match(new RegExp(`^${name}: (.*)$`, 'm'))?.[1] ?? '';
    const text = (name) => field(name).replace(/^"|"$/g, '');
    return {
      url: file.replace('.md', ''), title: text('title'), description: text('description'), category: field('category'),
      keywords: list(field('keywords')), body, sections: sectionsOf(body),
    };
  });
const index = prepare(pages);
const finds = (query, within = 3) => search(index, query).slice(0, within).map((result) => result.page.url);

test('people find the page with their own words', () => {
  const asked = {
    'camera not found': 'camera-not-found',
    'sony camera wont connect to iphone': 'camera-not-found',
    'picture profile greyed out': 'picture-profile-greyed-out',
    'picture profile grayed out': 'picture-profile-greyed-out',
    'creative look not available': 'creative-look-greyed-out',
    'where is the password': 'access-authentication',
    'forgot camera password': 'access-authentication',
    'wifi password': 'access-authentication',
    'wifi pasword': 'access-authentication',
    'fingerprint changed': 'security-key-changed',
    'photos too blue': 'colors-changed',
    'orange photos': 'colors-changed',
    'cant delete photos': 'writing-to-memory-card',
    'gps in photos': 'photo-location',
    'geotag': 'photo-location',
    'usb c cable': 'usb-cable',
    'lightning': 'usb-cable',
    'personal hotspot': 'iphone-hotspot',
    'a7 iv': 'supported-cameras',
    'ilce-7m4': 'supported-cameras',
    'α6700 pc remote': 'turn-on-pc-remote',
    'price': 'lutaro-pro',
    'refund': 'lutaro-pro',
    'lost my profiles': 'profiles-missing',
    'icloud sync': 'icloud-sync',
    'backup': 'share-backup',
    'transfer settings to another camera': 'copy-between-cameras',
    'where is pp8': 'picture-profile-greyed-out',
    'what does knee do': 'picture-profile-settings',
    'incomplete profiles': 'import-profiles',
    'raw': 'picture-profile-or-creative-look',
    'wb follow': 'white-balance-follow',
    'intel mac': 'iphone-ipad-mac',
    'siri': 'keyboard-shortcuts',
    'contact': 'send-report',
  };
  for (const [query, page] of Object.entries(asked)) {
    assert.ok(finds(query).includes(page), `"${query}" should find ${page}, found ${finds(query)}`);
  }
});

test('a message copied from the screen finds its answer', () => {
  const messages = {
    'Your camera didn’t publish a Wi-Fi hotspot to join': 'bluetooth-problems',
    "The camera is still releasing its previous secure session": 'password-problems',
    'Writing to memory card. Unable to operate.': 'writing-to-memory-card',
    'No Camera Answered': 'camera-not-found',
    'Not connected: camera’s security key changed': 'security-key-changed',
  };
  for (const [message, page] of Object.entries(messages)) {
    assert.ok(finds(message, 2).includes(page), `"${message}" should find ${page}, found ${finds(message, 2)}`);
  }
});

test('a result leads to the right place on its page', () => {
  const place = (query) => {
    const [first] = search(index, query);
    return [first.page.url, first.section?.heading ?? ''];
  };
  // The whole page is about these words, so the reader starts at the top.
  for (const [query, page] of Object.entries({
    'picture profile greyed': 'picture-profile-greyed-out',
    'picture profile grayed out': 'picture-profile-greyed-out',
    'sony picture profile greyed': 'picture-profile-greyed-out',
    'creative look greyed': 'creative-look-greyed-out',
    'camera not found': 'camera-not-found',
    'wrong password': 'password-problems',
    'usb cable': 'usb-cable',
  })) assert.deepEqual(place(query), [page, ''], query);
  // One part of the page is closer to what was asked.
  assert.deepEqual(place('refund'), ['lutaro-pro', 'Refunds']);
  assert.deepEqual(place('where is pp8'), ['picture-profile-greyed-out', 'Where did PP7, PP8 and PP9 go?']);
  assert.deepEqual(place('picture profile greyed log shooting'), ['picture-profile-greyed-out', 'Turn off Log Shooting']);
  assert.deepEqual(place('the camera is still releasing its previous secure session'), ['password-problems', '“The camera is still releasing its previous secure session”']);
  const backup = search(index, 'back up').find((result) => result.page.url === 'share-backup');
  assert.equal(backup.section?.heading ?? '', 'Back up everything');
});

test('half-typed words and typos still work', () => {
  assert.ok(finds('blueto').includes('bluetooth-problems'));
  assert.ok(finds('pasword').some((page) => ['access-authentication', 'password-problems'].includes(page)));
  assert.ok(finds('hotpsot').some((page) => page.includes('hotspot')));
  // A single letter is the start of the next word, not the F in a keyboard shortcut.
  for (let i = 'camera n'.length; i <= 'camera not found'.length; i += 1) assert.ok(finds('camera not found'.slice(0, i)).length > 1);
  assert.ok(near('bluetoth', 'bluetooth'));
  assert.ok(!near('usb', 'cable'));
});

test('nonsense finds nothing, and so does nothing', () => {
  assert.deepEqual(search(index, 'xqzwv'), []);
  assert.deepEqual(search(index, '  '), []);
  assert.deepEqual(search(index, '?!'), []);
});

test('one spelling for camera names and Wi-Fi', () => {
  assert.equal(normalize('α7 IV'), 'a7iv');
  assert.equal(normalize('Wi-Fi'), normalize('wifi'));
  assert.equal(normalize('Wi‑Fi'), 'wifi');
  assert.deepEqual(words('ILCE-7M4'), words('a7 IV'));
  assert.deepEqual(words('ZV-E10 II'), words('zve10ii'));
  assert.deepEqual(words('WB'), words('white balance'));
});

test('sections keep their text and lose the markup', () => {
  const sections = sectionsOf('Intro **bold**.\n\n## One [link](/x/)\n\n- a\n- b\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n```menu\nX → Y = On\n```\n\n> [!NOTE]\n> Mind this.', ['one-link']);
  assert.deepEqual(sections[0], { heading: '', anchor: '', text: 'Intro bold.' });
  assert.equal(sections[1].heading, 'One link');
  assert.equal(sections[1].anchor, 'one-link');
  assert.match(sections[1].text, /^a b · A · B · · 1 · 2 · X → Y = On Mind this\.$/);
  assert.ok(snippet({ text: `${'word '.repeat(80)}needle ${'word '.repeat(80)}` }, 'needle').includes('needle'));
});

test('the words someone searched for are marked, and the text stays whole', () => {
  const found = (text, query) => marks(text, meant(index, query)).filter(([, hit]) => hit).map(([piece]) => piece);
  assert.deepEqual(found('Camera not found? What to check', 'the camera'), ['Camera']);
  assert.deepEqual(found('Picture Profile is greyed out', 'picture profile grayed'), ['Picture', 'Profile', 'greyed']);
  assert.deepEqual(found('Join a Wi-Fi network', 'wifi'), ['Wi-Fi']);
  assert.deepEqual(found('Wrong password', 'pasword'), ['password']);
  assert.deepEqual(found('Want to pair? Don’t', 'wont pair'), ['pair']);
  assert.deepEqual(found('Nothing here', ''), []);
  const text = 'α6700: “PC Remote” isn’t on.';
  assert.equal(marks(text, meant(index, 'pc remote a6700')).map(([piece]) => piece).join(''), text);
});

test('headings and tables get hooks and keep their words', () => {
  const text = (value) => ({ type: 'text', value });
  const row = (...cells) => ({ type: 'tableRow', children: cells.map((cell) => ({ type: 'tableCell', children: [text(cell)] })) });
  const heading = { type: 'heading', depth: 2, children: [text('1. Wake the camera')] };
  const wide = { type: 'table', children: [row('Setting', 'At first', 'What it does'), row('Keep', 'On', 'The camera stays where it was')] };
  const keys = { type: 'table', children: [row('To do this', 'Mac', 'iPad'), row('Find', '⌘F', '⌘F')] };
  remarkHelp()({ type: 'root', children: [heading, wide, keys] });
  assert.deepEqual(heading.children.map((child) => child.value ?? child.children[0].value), ['1.', ' Wake the camera']);
  assert.deepEqual(wide.data.hProperties.className, ['wide-table']);
  assert.deepEqual(keys.data.hProperties.className, ['narrow-table']);
  assert.deepEqual(wide.children[1].children.map((cell) => cell.data.hProperties.dataLabel), [undefined, 'At first', 'What it does']);
});

test('menu paths and boxes', () => {
  const read = (html) => html.replace(/<[^>]+>/g, '');
  assert.equal(read(menuHtml('Network → Wi-Fi = On')), 'MENU → Network → Wi-Fi = On');
  assert.match(menuHtml('Network → Wi-Fi = On'), /^<span class="path">.*<strong>On<\/strong><\/span><\/span><\/span><\/span>$/);
  assert.match(menuHtml('FX2 | Setup → <USB>'), /<span class="path-for">FX2<\/span> /);
  assert.equal(read(menuHtml('FX2 | Setup → <USB>')), 'FX2 MENU → Setup → &lt;USB&gt;');
  const tree = { type: 'root', children: [
    { type: 'link', url: '/help/x/', children: [] },
    { type: 'link', url: 'https://example.com', children: [] },
    { type: 'blockquote', children: [{ type: 'paragraph', children: [{ type: 'text', value: '[!TIP]\nHello' }] }] },
  ] };
  remarkHelp({ base: '/folder' })(tree);
  assert.equal(tree.children[0].url, '/folder/help/x/');
  assert.equal(tree.children[1].url, 'https://example.com');
  assert.deepEqual(tree.children[2].data.hProperties.className, ['note', 'note-tip']);
  assert.equal(tree.children[2].children[0].children[0].value, 'Hello');
});

test('the camera list says what the reviewed catalog says', async () => {
  const { catalogView } = await import('./camera-catalog.mjs');
  const view = catalogView(JSON.parse(readFileSync(new URL('../data/camera-support-catalog.json', import.meta.url), 'utf8')));
  const { body } = pages.find((page) => page.url === 'supported-cameras');
  const row = (name) => body.match(new RegExp(`\\| \\*\\*${name}\\*\\* \\| (.*?) \\|`))[1].split(', ').sort();
  assert.deepEqual(row('Tested by us'), view.cameras.map((camera) => camera.marketingName).sort());
  const full = view.documented.filter((camera) => camera.pictureProfile === 'Full').map((camera) => camera.marketingName).sort();
  assert.deepEqual(row('Expected to work'), full);
  assert.equal(full.length, 15, 'the page says "Fifteen more"');
});
