import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { byFamily, found, names } from './camera-find.mjs';
import { catalogView, sonyOnlyModels } from './camera-catalog.mjs';

const read = (name) => JSON.parse(readFileSync(new URL(`../data/${name}.json`, import.meta.url)));
const view = catalogView(read('camera-support-catalog'));
const all = [...view.cameras, ...view.documented, ...sonyOnlyModels(read('sony-ptp3-models'), view)];
const search = (typed) => all.filter((camera) => found(names(camera), typed)).map((camera) => camera.marketingName);

test('every way to write α6700 finds it alone', () => {
  for (const typed of ['α6700', 'a6700', 'A6700', '6700', 'ILCE-6700', 'ilce6700', 'a 6700', 'a-6700', ' 6700 ', 'Sony α6700', 'Alpha 6700'])
    assert.deepEqual(search(typed), ['α6700'], typed);
});

test('generations: Roman, as a number, and as in the code', () => {
  for (const typed of ['a7 iv', 'α7IV', 'a7iv', 'a7 4', 'a7 mark iv', 'a7 mark 4', 'a7 mk 4', 'a7m4', 'ILCE-7M4']) assert.deepEqual(search(typed), ['α7 IV'], typed);
  assert.deepEqual(search('zv-e10 2'), ['ZV-E10 II']);
});

test('part of a name lists all that share it', () => {
  assert.deepEqual(search('fx3').sort(), ['FX3', 'FX30']);
  assert.ok(search('a7r').length >= 4);
});

test('the list goes α, ZV, RX, FX, then the rest', () => {
  const order = [...all].sort(byFamily).map((camera) => camera.marketingName);
  assert.deepEqual(order.map((name) => /^(?:α|ZV|RX|FX)/.exec(name)?.[0] ?? 'rest').filter((family, i, list) => family !== list[i - 1]), ['α', 'ZV', 'RX', 'FX', 'rest']);
  const at = (name) => order.indexOf(name);
  assert.ok(at('α1') < at('α1 II') && at('α1 II') < at('α7 IV') && at('α9 III') < at('α6700') && at('FX3') < at('FX30'));
});

test('other names from the catalog work', () => assert.deepEqual(search('ILME-FX3A'), ['FX3']));
test('nothing typed is every camera, a stranger is none', () => {
  assert.equal(search('').length, all.length);
  assert.equal(search(' - ').length, all.length);
  assert.deepEqual(search('X-T5'), []);
});
test('every camera is found by its own name and its code', () => {
  for (const camera of all) for (const typed of [camera.marketingName, camera.bodyCode, ...(camera.aliases ?? [])]) assert.ok(search(typed).includes(camera.marketingName), typed);
});
