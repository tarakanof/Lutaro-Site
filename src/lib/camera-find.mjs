/**
 * "Find your camera": what a reader types against the names a camera goes by.
 * α6700, a6700, 6700, ILCE-6700, "Sony A 6700" and "Alpha 6700" are one camera.
 */

/** Only letters and digits, small, with α as a. */
export const plain = (text) =>
  text.toLowerCase().replace(/alpha|α/g, 'a').replace(/sony/g, '').replace(/\b(?:mark|mk)\b/g, '').normalize('NFKD').replace(/[^a-z0-9]/g, '');

const ROMAN = { 2: 'ii', 3: 'iii', 4: 'iv', 5: 'v', 6: 'vi', 7: 'vii' };

/** Everything a camera can be found by, for its row: names, codes, and the short code people use, a7m4 for ILCE-7M4. */
export function names({ marketingName, bodyCode, aliases = [] }) {
  const codes = [bodyCode, ...aliases];
  const short = codes.filter((code) => code.startsWith('ILCE-')).map((code) => code.replace('ILCE-', 'a'));
  return [...new Set([marketingName, ...codes, ...short].map(plain))].join(' ');
}

const FAMILIES = ['α', 'ZV', 'RX', 'FX'];
const family = ({ marketingName }) => (FAMILIES.findIndex((start) => marketingName.startsWith(start)) + FAMILIES.length + 1) % (FAMILIES.length + 1);
/** The order of the list: α, ZV, RX and FX, then everything else, each by name with numbers as numbers. */
export const byFamily = (a, b) => family(a) - family(b) || a.marketingName.localeCompare(b.marketingName, 'en', { numeric: true });

/** `known` is a row's names. A generation may be typed as a number: a7 4 is α7 IV. */
export function found(known, typed) {
  const want = plain(typed);
  if (!want) return true;
  const numbered = typed.replace(/\b(?:mark|mk)(?=\s*\d)/i, ' ').trim().match(/^(.*[a-z0-9])\s+([2-7])$/i);
  const wants = [want, numbered && plain(numbered[1]) + ROMAN[numbered[2]]].filter(Boolean);
  return known.split(' ').some((name) => wants.some((one) => name.includes(one)));
}
