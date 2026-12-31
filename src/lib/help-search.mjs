/**
 * The help search. No library and no server: the build writes one JSON file
 * (src/pages/help/search.json.ts) and this file reads it in the browser.
 *
 * A page matches when every word of the query is somewhere in it, whole, as a
 * beginning, as a synonym or with a typo. If no page has all the words, pages
 * with most of them are shown.
 */

const ROMAN = 'viii|vii|vi|iv|ix|iii|ii|v|i';
/** Sony's model codes, as printed under the camera, to the names people say. */
const MODELS = { a7m3: 'a7iii', a7m4: 'a7iv', a7m5: 'a7v', a7rm4: 'a7riv', a7rm5: 'a7rv', a7sm3: 'a7siii', a7cm2: 'a7cii', a9m3: 'a9iii', a1m2: 'a1ii', zve10m2: 'zve10ii', zve1: 'zve1' };

export function normalize(text) {
  return text
    .toLowerCase()
    .replace(/α/g, 'a')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[‐‑–—]/g, '-')
    .replace(/[’']/g, '')
    .replace(/\bilce-?/g, 'a')
    .replace(/\bzv-e/g, 'zve')
    .replace(/\bwi[- ]?fi\b/g, 'wifi')
    .replace(/\bs-(log|gamut|cinetone)/g, 's$1')
    .replace(/\busb-c\b/g, 'usbc usb')
    .replace(/\be-mail/g, 'email')
    .replace(new RegExp(`\\b(a\\d[a-z]?|zve10|rx1r) (${ROMAN})\\b`, 'g'), '$1$2');
}

const STOP = new Set('a an and are as at be but by can cant do does dont for from get has have how i if in is it its me my of on or our so that the their then there this to was what when where which why will with you your'.split(' '));

/** Words that mean the same here. The first one is what both sides become. */
const SAME = [
  ['grey', 'gray', 'greyed', 'grayed', 'disabled', 'unavailable', 'locked'],
  ['color', 'colour'],
  ['password', 'passcode', 'login', 'credentials', 'username'],
  ['location', 'gps', 'geotag', 'geotagging', 'coordinates'],
  ['remove', 'delete', 'erase'],
  ['buy', 'purchase', 'price', 'cost', 'pay', 'payment', 'subscription'],
  ['backup', 'back-up'],
  ['copy', 'transfer', 'clone', 'move'],
  ['look', 'recipe', 'preset', 'simulation', 'film'],
  ['fingerprint', 'hostkey'],
  ['find', 'found', 'discover', 'detect', 'detected'],
  ['cable', 'wire', 'wired', 'cord', 'tether'],
  ['mac', 'macbook', 'macos', 'imac', 'computer'],
  ['iphone', 'phone', 'ios'],
  ['ipad', 'tablet', 'ipados'],
  ['picture', 'pictures'],
  ['photo', 'photos', 'image', 'images'],
];
const SYNONYM = new Map(SAME.flatMap(([main, ...others]) => others.map((other) => [other, main])));
const SHORT = { wb: ['white', 'balance'], pp: ['picture', 'profile'], cl: ['creative', 'look'] };

const stem = (word) => {
  if (word.length > 5 && word.endsWith('ing')) return word.slice(0, -3).replace(/([^aeiouls])\1$/, '$1');
  if (word.length > 4 && word.endsWith('ed')) return word.slice(0, -2).replace(/([^aeiouls])\1$/, '$1');
  if (word.length > 3 && word.endsWith('s') && !word.endsWith('ss')) return word.slice(0, -1);
  return word;
};

const base = (word) => {
  const known = MODELS[word] ?? SYNONYM.get(word) ?? word;
  return SYNONYM.get(stem(known)) ?? stem(known);
};

export const words = (text) =>
  (normalize(text).match(/[a-z0-9]+/g) ?? []).flatMap((word) => SHORT[word] ?? [word]).map(base);

/** True when one letter was added, dropped, swapped or mistyped (two in long words). */
export function near(a, b) {
  const allowed = Math.min(a.length, b.length) >= 8 ? 2 : 1;
  if (Math.abs(a.length - b.length) > allowed) return false;
  let before = [];
  let row = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i += 1) {
    const next = [i];
    for (let j = 1; j <= b.length; j += 1) {
      const same = a[i - 1] === b[j - 1] ? 0 : 1;
      next[j] = Math.min(row[j] + 1, next[j - 1] + 1, row[j - 1] + same);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) next[j] = Math.min(next[j], before[j - 2] + 1);
    }
    before = row;
    row = next;
  }
  return row[b.length] <= allowed;
}

/** The words of a search that say something. A single letter after other words is a word that is still being typed. */
function askedFor(query) {
  const typed = words(query);
  const useful = typed.filter((word) => !STOP.has(word));
  const asked = useful.length ? useful : typed;
  if (asked.length > 1 && asked.at(-1).length === 1) asked.pop();
  return [...new Set(asked)];
}

const WEIGHT = { title: 12, keywords: 9, heading: 6, description: 4, text: 1 };

/** Turns the JSON of search.json into something quick to ask. */
export function prepare(pages) {
  const vocabulary = new Set();
  const read = (text) => {
    const list = words(text);
    list.forEach((word) => vocabulary.add(word));
    return new Set(list);
  };
  const prepared = pages.map((page) => ({
    page,
    title: read(page.title),
    keywords: read(page.keywords.join(' ')),
    description: read(page.description),
    plain: normalize([page.title, ...page.keywords].join(' . ')),
    sections: page.sections.map((section) => ({
      section,
      heading: read(section.heading),
      text: read(section.text),
      plain: normalize(`${section.heading} ${section.text}`),
    })),
  }));
  return { prepared, vocabulary: [...vocabulary] };
}

/** The words in the index that a typed word can stand for, with how sure we are. */
function meanings(word, vocabulary) {
  const found = new Map();
  for (const known of vocabulary) {
    if (known === word) found.set(known, 1);
    else if (word.length >= 2 && known.startsWith(word)) found.set(known, 0.6);
  }
  if (found.size === 0 && word.length >= 4) {
    for (const known of vocabulary) if (known.length >= 4 && near(word, known)) found.set(known, 0.95);
  }
  return found;
}

const best = (set, options) => {
  let top = 0;
  for (const [word, sure] of options) if (sure > top && set.has(word)) top = sure;
  return top;
};

/**
 * Where on the page a result leads: a section, or null for the top.
 *
 * Words of the page's title say nothing about a section, because the whole page
 * is about them. So when the title has most of what was asked, the reader starts
 * at the top, unless a heading is a clearly closer match, or a word that the title
 * lacks, and that is not on most pages, points to one place.
 */
function place(entry, options, rarity, inTitle, perSection, beyondTitle) {
  const first = (scores, least) => {
    const top = Math.max(...scores);
    return top > least ? entry.sections[scores.indexOf(top)].section : null;
  };
  const sum = (list) => list.reduce((all, one) => all + one, 0);
  const covered = sum(rarity.filter((_, i) => inTitle[i])) / sum(rarity);
  if (covered < 0.5) return first(perSection, 0);
  if (covered < 1) return first(beyondTitle, 2);
  // All the words are in the title and in a heading: the shorter one is closer to what was asked.
  const share = (set) => (options.every((option) => best(set, option) > 0) ? options.length / [...set].filter((word) => !STOP.has(word)).length : 0);
  return first(entry.sections.map((section) => share(section.heading)), 1.5 * share(entry.title));
}

export function search(index, query, limit = 12) {
  const asked = askedFor(query);
  if (asked.length === 0) return [];
  const options = asked.map((word) => meanings(word, index.vocabulary));
  let phrase = normalize(query).trim();
  // A misspelled word that can only mean one word is put right in the phrase too.
  asked.forEach((word, i) => {
    const [only, second] = options[i].keys();
    if (only && !second && !only.startsWith(word)) phrase = phrase.replace(word, only);
  });
  // "Wi-Fi" is on most pages and "password" on few, so "password" says more about what is wanted.
  const has = (entry, option) => [entry.title, entry.keywords, entry.description, ...entry.sections.flatMap((s) => [s.heading, s.text])]
    .some((set) => best(set, option) > 0);
  const rarity = options.map((option) => {
    const pages = index.prepared.filter((entry) => has(entry, option)).length;
    return 1 + Math.log(index.prepared.length / Math.max(1, pages));
  });

  const results = [];
  for (const entry of index.prepared) {
    let score = 0;
    let hits = 0;
    const perSection = entry.sections.map(() => 0);
    const beyondTitle = entry.sections.map(() => 0);
    const inTitle = options.map((option) => best(entry.title, option) > 0);
    options.forEach((option, asking) => {
      let word = Math.max(best(entry.title, option) * WEIGHT.title, best(entry.keywords, option) * WEIGHT.keywords, best(entry.description, option) * WEIGHT.description);
      entry.sections.forEach((section, i) => {
        const here = best(section.heading, option) * WEIGHT.heading + best(section.text, option) * WEIGHT.text;
        perSection[i] += here * rarity[asking];
        if (!inTitle[asking]) beyondTitle[i] += here * rarity[asking];
        word = Math.max(word, here);
      });
      if (word > 0) hits += 1;
      score += word * rarity[asking];
    });
    if (hits === 0) continue;
    // A message copied from the screen should lead straight to its paragraph.
    if (phrase.includes(' ')) {
      if (entry.plain.includes(phrase)) score += 20;
      entry.sections.forEach((section, i) => {
        if (section.plain.includes(phrase)) { perSection[i] += 20; beyondTitle[i] += inTitle.every(Boolean) ? 0 : 20; score += 8; }
      });
    }
    results.push({ page: entry.page, section: place(entry, options, rarity, inTitle, perSection, beyondTitle), hits, score });
  }
  const most = Math.max(0, ...results.map((result) => result.hits));
  // All the words if any page has them; otherwise the pages with the most of them.
  return results
    .filter((result) => result.hits === most)
    .sort((a, b) => b.score - a.score || a.page.title.localeCompare(b.page.title))
    .slice(0, limit);
}

/** About 150 characters of a section around the first word that matched. */
export function snippet(section, query, length = 150) {
  const text = section?.text ?? '';
  const asked = words(query).filter((word) => !STOP.has(word));
  let at = 0;
  for (const match of text.matchAll(/[\p{L}\p{N}]+(?:-[\p{L}\p{N}]+)*/gu)) {
    if (words(match[0]).some((word) => asked.some((one) => word.startsWith(one)))) { at = match.index; break; }
  }
  if (text.length <= length) return text;
  let from = Math.max(0, at - 50);
  if (from > 0) from = text.indexOf(' ', from) + 1;
  const cut = text.slice(from, from + length);
  const end = from + length >= text.length ? cut : cut.slice(0, cut.lastIndexOf(' '));
  return `${from > 0 ? '… ' : ''}${end}${from + length < text.length ? ' …' : ''}`;
}

/** Every word on the pages that a search stands for: other forms, synonyms, and the right spelling of a typo. */
export function meant(index, query) {
  return new Set(askedFor(query).flatMap((word) => [...meanings(word, index.vocabulary).keys()]));
}

/** The text in pieces, `[piece, found]`, so that those words can be marked. */
export function marks(text, wanted) {
  const pieces = [];
  let from = 0;
  for (const match of text.matchAll(/[\p{L}\p{N}]+(?:[-’'][\p{L}\p{N}]+)*/gu)) {
    if (!words(match[0]).some((word) => wanted.has(word))) continue;
    if (match.index > from) pieces.push([text.slice(from, match.index), false]);
    pieces.push([match[0], true]);
    from = match.index + match[0].length;
  }
  if (from < text.length) pieces.push([text.slice(from), false]);
  return pieces;
}

/** Splits a page's Markdown at its headings, as plain text. `anchors` are the ids Astro gave them, in order. */
export function sectionsOf(markdown, anchors = []) {
  const sections = [{ heading: '', anchor: '', lines: [] }];
  let heading = 0;
  let fenced = false;
  for (const line of markdown.split('\n')) {
    if (line.startsWith('```')) { fenced = !fenced; continue; }
    const match = !fenced && line.match(/^#{2,3}\s+(.*)$/);
    if (match) sections.push({ heading: plain(match[1]), anchor: anchors[heading++] ?? '', lines: [] });
    else if (!/^\s*\|?[\s:|-]+\|?\s*$/.test(line)) sections.at(-1).lines.push(line);
  }
  return sections
    .map(({ lines, ...section }) => ({ ...section, text: plain(lines.join(' ')) }))
    .filter((section) => section.heading || section.text);
}

const plain = (markdown) =>
  markdown
    .replace(/!\[([^\]]*)\]\([^)]*\)/g, ' ')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/<[^>]+>/g, ' ')
    .replace(/^\s*(?:>\s*)?\[!\w+\]/g, ' ')
    .replace(/\[!(?:NOTE|TIP|WARNING)\]/g, ' ')
    .replace(/(^|\s)(?:>|[-*]|\d+\.)(?=\s)/g, '$1')
    .replace(/[*`]/g, '')
    .replace(/\s*\|\s*/g, ' · ')
    .replace(/\s+/g, ' ')
    .replace(/^[\s·]+|[\s·]+$/g, '');
