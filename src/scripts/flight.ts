/**
 * Draws the hero's slides on their way from the box into the camera: one canvas, one picture per scroll position.
 * The camera, the sun, the poses and the light on every slide come from the Blender scene (blender/flight_bake.py),
 * so a shadow is worked out here the way Blender does it: walk from the point towards the sun and see what is in the way.
 */
export interface Numbers {
  box: number[]; ratio: number; lens: number; shift: number; eye: number[]; rot: number[]; sun: number[]; top: number; turn: number; toaster: number[];
  deck: number[]; lever: number[]; pull: number[]; pusher: number[][]; crate: number[]; plate: number[]; press: number[]; still: number[];
  slides: { name: string; poses: number[][]; light: number[][][] }[];
}
export type Pictures = Record<'base' | 'mask' | 'floor' | 'deck' | 'crate' | 'slides' | 'lever', ImageBitmap>;

const MOST = 22; // slides, the lever's knob and arm, and what stands around the slide in the box
const COMMON = `#version 300 es
precision highp float;
uniform vec3 eye, sun, C[${MOST}], X[${MOST}], Y[${MOST}], N[${MOST}]; uniform vec2 S[${MOST}]; uniform int movers, everything;
const float SUN = .0061; // half the angle of the sun: how fast a shadow softens
float box(vec2 p, vec2 size, float r) { vec2 q = abs(p) - size + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }
// how much of card i a cone from p along d meets; at is where
float meets(int i, vec3 p, vec3 d, float spread, out vec2 at) {
  float e = dot(d, N[i]), t = dot(C[i] - p, N[i]) / e; at = vec2(9.);
  if (abs(e) < 1e-3 || t < .03) return 0.;
  vec3 q = p + d * t - C[i]; at = vec2(dot(q, X[i]), dot(q, Y[i]));
  float w = (t * spread + .012) / max(abs(e), .2);
  return 1. - smoothstep(-w, w, box(at, S[i], .28));
}
float sunlight(vec3 p, int self, int last) {
  float v = 1.; vec2 at;
  for (int i = 0; i < last; i++) if (i != self) v *= 1. - meets(i, p, sun, SUN, at);
  return v;
}
vec3 light(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
vec3 screen(vec3 c) { c = clamp(c, 0., 1.); return mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); }
// Khronos PBR Neutral, the view the renders use
vec3 neutral(vec3 c) {
  float x = min(c.r, min(c.g, c.b)), o = x < .08 ? x - 6.25 * x * x : .04; c -= o;
  float p = max(c.r, max(c.g, c.b)); if (p < .76) return c;
  float n = 1. - .0576 / (p - .52); c *= n / p; return mix(c, vec3(n), 1. - 1. / (.15 * (p - n) + 1.));
}
vec3 print(sampler2D t, int i, vec2 at, float blur) { vec2 q = clamp(vec2(at.x, -at.y) / 5.2 + .5, .02, .98); return light(textureLod(t, (q + vec2(i % 4, i / 4)) / vec2(4, 3), blur).rgb); }
`;
const PLACE = `#version 300 es
in vec2 a; out vec2 uv; void main() { uv = a; gl_Position = vec4(a.x * 2. - 1., 1. - a.y * 2., 0, 1); }`;
const PLACE_CARD = `#version 300 es
precision highp float;
in vec2 a; uniform vec3 eye, c, x, y, n; uniform mat3 rot; uniform vec4 view, frame; out vec3 on;
void main() {
  on = c + n * .11 + ((a.x * 2. - 1.) * x + (1. - a.y * 2.) * y) * 2.9;
  vec3 q = (on - eye) * rot; // the turn of the camera, undone
  vec2 art = vec2(.5 + q.x / -q.z * view.x, .5 - (q.y / -q.z * view.x - view.y) / view.z), p = (art - frame.xy) / frame.zw;
  gl_Position = vec4((p.x * 2. - 1.) * -q.z, (1. - p.y * 2.) * -q.z, 0, -q.z);
}`;
const SCENE = `${COMMON}
in vec2 uv; out vec4 o; uniform sampler2D base, mask, floorShade, deck, crate, slides, lever; uniform mat3 rot;
uniform vec4 view, frame, deckBox, crateBox, leverBox; uniform vec3 plate, across; uniform float top, down, wide; uniform vec2 fade;
float corner(vec3 p) { vec2 e = abs(vec2(dot(p - plate, across), p.z - plate.z)) / wide; e *= e * e * e * e; return e.x + e.y; } // under 1: inside the rounded shape of the box's front
void main() {
  vec2 art = frame.xy + uv * frame.zw; vec3 c = light(texture(base, uv).rgb), m = texture(mask, uv).rgb;
  float inside = min(m.r, m.g); m.rg -= inside; 
  vec3 d = rot * vec3((art.x - .5) / view.x, ((.5 - art.y) * view.z + view.y) / view.x, -1.);
  vec2 q = (art - deckBox.xy) / (deckBox.zw - deckBox.xy);
  bool onDeck = all(greaterThan(q, vec2(0))) && all(lessThan(q, vec2(1)));
  if (onDeck) { // the lever is down: all four slots glow
    vec2 e = smoothstep(vec2(0), vec2(.02, .05), q) * smoothstep(vec2(0), vec2(.02, .05), 1. - q); q.y = clamp(q.y, .004, .996) / 3.;
    c = mix(c, light(texture(deck, q + vec2(0, 2. / 3.)).rgb), down * e.x * e.y);
  }
  if (m.r > .02 && d.z < 0.) { // the floor
    vec3 p = eye - d * eye.z / d.z;
    vec3 shade = light(texture(floorShade, uv).rgb) * 1.06; float lit = smoothstep(1., 1.3, c.r / max(shade.r, 1e-3)); // no second shadow where there is one
    if (p.y < 60. && lit > 0.) c = mix(c, min(c, shade), (1. - sunlight(p, -1, movers + 2)) * m.r * lit);
  }
  vec2 k = (art - crateBox.xy) / (crateBox.zw - crateBox.xy);
  if (inside > .6 && all(greaterThan(k, vec2(0))) && all(lessThan(k, vec2(1)))) { // the box: its front, or the upper edges of what stands in it
    vec3 n = vec3(across.y, -across.x, 0), p = eye + d * dot(plate - eye, n) / dot(d, n), p2 = p - d / dot(d, n); // where the ray meets the front and the back of the plate, 1 apart
    float e = corner(p), e2 = corner(p2); bool front = min(e, e2) < 1.03; // 3% more, for the soft edge
    if (e > 1.) p = front ? mix(p, p2, clamp((e - 1.) / max(e - e2, 1e-3), 0., 1.)) : eye + d * (12.1 - eye.z) / d.z;
    if (front || m.b < .5) c = mix(c, min(c, light(texture(crate, k).rgb)), 1. - sunlight(p, -1, movers));
  }
  if (onDeck && m.g > .02) { // the top of the camera
    vec3 p = eye + d * (top - eye.z) / d.z, r = reflect(normalize(d), vec3(0, 0, 1)), shade = light(texture(deck, q).rgb), dull = light(texture(deck, q + vec2(0, 1. / 3.)).rgb), see = vec3(0); float hidden = 0.; vec2 at;
    vec3 gloss = max(c - dull, 0.); float f = max(dull.r, dull.g) < .06 ? .75 : .06 + .7 * pow(1. - r.z, 5.);
    c = mix(c, min(c, shade), (1. - sunlight(p, -1, movers)) * m.g);
    for (int i = 0; i < movers; i++) {
      float h = (meets(i, p, r, .02, at) + meets(i, p, r, .2, at)) * .5 * (1. - hidden);
      if (h > 0.) { see += h * 1.2 * print(slides, i, at, 4.5); hidden += h; }
    }
    m.g = smoothstep(.5, 1., m.g); c = max(c - gloss * hidden * m.g, 0.) + see * f * m.g;
  }
  c = screen(c);
  vec4 l = texture(lever, clamp((art - leverBox.xy) / leverBox.zw, 0., 1.)); c = mix(c, l.rgb, l.a);
  float a = fade.y > fade.x ? smoothstep(fade.x, fade.y, art.y) : 1.; o = vec4(c * a, a);
}`;
const CARD = `${COMMON}
in vec3 on; out vec4 o; uniform sampler2D slides, mask, base; uniform vec2 canvas; uniform float top, dots; uniform vec3 paper[4], film[4], gloss[4]; uniform vec4 lip; uniform int me, inBox; uniform bool slotted;
vec3 grid(vec3 g[4], vec2 p) { p = clamp(p, -1.4, 1.4) * .5 + .5; return mix(mix(g[2], g[3], p.x), mix(g[0], g[1], p.x), p.y); }
void main() {
  vec3 x = X[me], y = Y[me], n = N[me], d = normalize(on - eye); vec2 at = vec2(dot(on - C[me], x), dot(on - C[me], y)), slip = vec2(dot(d, x), dot(d, y)) / -dot(d, n);
  float px = max(length(vec2(dFdx(at.x), dFdy(at.x))), length(vec2(dFdx(at.y), dFdy(at.y)))), face = clamp(.5 - box(at, vec2(2.5), .28) / px, 0., 1.), a = face;
  vec2 lodx = dFdx(at) * dots, lody = dFdy(at) * dots; float lod = max(0., log2(max(length(lodx), length(lody))) - .35);
  for (int i = 1; i < 5; i++) a = max(a, clamp(.5 - box(at + slip * .055 * float(i), vec2(2.5), .28) / px, 0., 1.)); // the thickness of the mount
  if (slotted) { // hidden by the front edge of the slot
    float t = (top + .1 - eye.z) / d.z; vec3 q = eye + d * t; if (on.z < top + .1) a *= clamp(.5 + (dot(q.xy - lip.xy, lip.zw) + .16) / (px * 1.4), 0., 1.);
  }
  vec2 here = vec2(gl_FragCoord.x, canvas.y - gl_FragCoord.y); float before = inBox > 0 ? texture(mask, here / canvas).b : 0.; // what stands in front of it in the box
  if (before > .999) discard;
  if (a <= 0.) discard;
  vec3 h = normalize(sun - d); float q = dot(n, h), r = .372, k2 = q * q * (r - 1.) + 1.; // the paper's sheen
  float sheen = max(dot(n, sun), 0.) > 0. ? 4.1 * r / (3.1416 * k2 * k2) * (.04 + .96 * pow(1. - dot(sun, h), 5.)) / (4. * max(-dot(d, n), .15)) : 0.;
  vec3 day = 1.305 * vec3(1, .94, .85) * max(dot(n, sun), 0.), c; float v = sunlight(on, me, inBox > 0 ? everything : movers);
  vec3 ink = print(slides, me, at, lod); float w = clamp(.5 - box(at, vec2(1.76, 1.18), .1) / px, 0., 1.);
  vec3 g = grid(gloss, at / vec2(1.3, .85)), f = max(ink - .04, 0.) / .96;
  vec2 rim = at + vec2(dot(sun, x), dot(sun, y)) / max(dot(sun, n), .1) * .084; float inside = clamp(.5 - box(rim, vec2(1.76, 1.18), .1) / max(px, .03), 0., 1.);
  c = mix(max(ink - .03, 0.) / .97 * (grid(paper, at / vec2(2.12, 2.)) + day * v) + sheen * v * vec3(1, .94, .85), 1.18 * f * (max(grid(film, at / vec2(1.3, .85)) - g, 0.) + day * v * inside * .82 + .29) + g, w);
  vec2 k = max(abs(at) - 2.22, 0.); k = k.x + k.y > 0. ? normalize(k) : vec2(0, 1); vec3 side = x * k.x * sign(at.x) + y * k.y * sign(at.y);
  c = mix(vec3(.82, .8, .76) * (grid(paper, vec2(0)) * .8 + 1.305 * vec3(1, .94, .85) * max(dot(side, sun), 0.) * v), c, face / max(a, 1e-3));
  o = vec4(mix(screen(neutral(c)), texture(base, (here + vec2(-2, 3)) / canvas).rgb, before) * a, a); // on that edge: its colour from just inside
}`;

export const context = (canvas: HTMLCanvasElement) =>
  canvas.getContext('webgl2', { alpha: true, antialias: false, depth: false, premultipliedAlpha: true, powerPreference: 'low-power' });

export function flight(gl: WebGL2RenderingContext, data: Numbers, pictures: Pictures) {
  const canvas = gl.canvas;
  const build = (vertex: string, fragment: string) => {
    const program = gl.createProgram()!;
    for (const [type, code] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]] as const) {
      const shader = gl.createShader(type)!;
      gl.shaderSource(shader, code); gl.compileShader(shader); gl.attachShader(program, shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(shader) ?? 'shader');
    }
    gl.bindAttribLocation(program, 0, 'a'); gl.linkProgram(program);
    const places = new Map<string, WebGLUniformLocation | null>();
    return { program, at: (name: string) => { if (!places.has(name)) places.set(name, gl.getUniformLocation(program, name)); return places.get(name)!; } };
  };
  const scene = build(PLACE, SCENE), card = build(PLACE_CARD, CARD), corners = gl.createBuffer(), textures: WebGLTexture[] = [];
  gl.bindBuffer(gl.ARRAY_BUFFER, corners);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  const units = { base: 0, mask: 1, floorShade: 2, deck: 3, slides: 4, lever: 5, crate: 6 };
  for (const [name, unit] of Object.entries(units)) {
    const texture = gl.createTexture()!; textures.push(texture);
    gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, pictures[name === 'floorShade' ? 'floor' : (name as keyof Pictures)]);
    const small = name === 'base' || name === 'mask' || name === 'slides';
    if (small) gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, small ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  }

  const { slides, box } = data, count = slides.length;
  const far = Math.hypot(...data.sun), sun = data.sun.map((v) => -v / far), turned = (data.turn * Math.PI) / 180;
  const frame = [box[0], box[1], box[2] - box[0], box[3] - box[1]], view = [data.lens, data.shift, data.ratio, 0];
  const C = new Float32Array(MOST * 3), X = new Float32Array(MOST * 3), Y = new Float32Array(MOST * 3), N = new Float32Array(MOST * 3), S = new Float32Array(MOST * 2);
  const cross = (i: number) => { for (let k = 0; k < 3; k++) N[i * 3 + k] = X[i * 3 + ((k + 1) % 3)] * Y[i * 3 + ((k + 2) % 3)] - X[i * 3 + ((k + 2) % 3)] * Y[i * 3 + ((k + 1) % 3)]; };
  const put = (i: number, c: number[], x: number[], y: number[], s: number[]) => { C.set(c, i * 3); X.set(x, i * 3); Y.set(y, i * 3); S.set(s, i * 2); cross(i); };
  const still = data.still.length / 11;
  for (let i = 0; i < still; i++) { const q = data.still.slice(i * 11, i * 11 + 11); put(count + 2 + i, q.slice(0, 3), q.slice(3, 6), q.slice(6, 9), q.slice(9)); }
  // between the poses: a smooth curve through the neighbours
  const curve = (list: number[][], t: number, k: number) => {
    const last = list.length - 1, i = Math.min(Math.floor(t * last), last - 1), f = t * last - i, b = list[i][k], c = list[i + 1][k], a = i ? list[i - 1][k] : 2 * b - c, d = i + 2 <= last ? list[i + 2][k] : 2 * c - b;
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3);
  };
  const line = (list: number[], t: number) => { const last = list.length - 1, i = Math.min(Math.floor(t * last), last - 1), f = t * last - i; return list[i] * (1 - f) + list[i + 1] * f; };
  const lights = new Float32Array(36);

  function draw(progress: number, fade: [number, number] = [0, 0]) {
    if (gl.isContextLost()) return;
    const p = Math.min(1, Math.max(0, progress)), down = line(data.press, p);
    slides.forEach(({ poses }, i) => {
      const v = [0, 1, 2, 3, 4, 5].map((k) => curve(poses, p, k)), [a, b, c] = v.slice(3).map((d) => (d * Math.PI) / 180);
      const [ca, sa, cb, sb, cc, sc] = [Math.cos(a), Math.sin(a), Math.cos(b), Math.sin(b), Math.cos(c), Math.sin(c)];
      put(i, v, [cc * cb, sc * cb, -sb], [cc * sb * sa - sc * ca, sc * sb * sa + cc * ca, cb * sa], [2.5, 2.5]);
    });
    const [ct, st] = [Math.cos(turned), Math.sin(turned)];
const pushed = (k: number) => data.pusher[k].map((v, i) => v + (data.pusher[k + 1][i] - v) * down);
    put(count, pushed(0), [ct, st, 0], [-st, ct, 0], [0.8, 1.72]); put(count + 1, pushed(2), [ct, st, 0], [-st, ct, 0], [0.9, 0.32]); // seen from the sun, a knob and its arm
    gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    for (const { program, at } of [scene, card]) {
      gl.useProgram(program);
      for (const [name, unit] of Object.entries(units)) gl.uniform1i(at(name), unit);
      gl.uniform3fv(at('C'), C); gl.uniform3fv(at('X'), X); gl.uniform3fv(at('Y'), Y); gl.uniform3fv(at('N'), N); gl.uniform2fv(at('S'), S);
      gl.uniform3fv(at('eye'), data.eye); gl.uniform3fv(at('sun'), sun); gl.uniformMatrix3fv(at('rot'), true, data.rot);
      gl.uniform4fv(at('view'), view); gl.uniform4fv(at('frame'), frame); gl.uniform1f(at('top'), data.top); gl.uniform1i(at('movers'), count); gl.uniform1i(at('everything'), count + 2 + still);
    }
    gl.useProgram(scene.program);
    gl.uniform4fv(scene.at('deckBox'), data.deck); gl.uniform4fv(scene.at('crateBox'), data.crate); gl.uniform3fv(scene.at('plate'), data.plate.slice(0, 3)); gl.uniform3fv(scene.at('across'), data.plate.slice(3, 6)); gl.uniform1f(scene.at('wide'), data.plate[6]); gl.uniform1f(scene.at('down'), down); gl.uniform2fv(scene.at('fade'), fade);
    gl.uniform4f(scene.at('leverBox'), data.lever[0] + data.pull[0] * down, data.lever[1] + data.pull[1] * down, data.lever[2], data.lever[3]);
    gl.disable(gl.BLEND); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.enable(gl.BLEND);
    gl.useProgram(card.program);
    gl.uniform1f(card.at('dots'), dots); gl.uniform2f(card.at('canvas'), canvas.width, canvas.height); gl.uniform4f(card.at('lip'), data.toaster[0], data.toaster[1], -st, ct);
    const order = slides.map((_, i) => i).sort((a, b) => away(b) - away(a));
    for (const i of order) {
      const { name, light } = slides[i], rows = light.length - 1, r = Math.min(Math.floor(p * rows), rows - 1), f = p * rows - r;
      for (let k = 0; k < 36; k++) lights[k] = light[r][Math.floor(k / 3)][k % 3] * (1 - f) + light[r + 1][Math.floor(k / 3)][k % 3] * f;
      gl.uniform3fv(card.at('paper'), lights.subarray(0, 12)); gl.uniform3fv(card.at('film'), lights.subarray(12, 24)); gl.uniform3fv(card.at('gloss'), lights.subarray(24));
      gl.uniform1i(card.at('me'), i); gl.uniform1i(card.at('slotted'), SLOTTED.includes(name) || i === count - 2 ? 1 : 0); gl.uniform1i(card.at('inBox'), name === 'blue-hour' && p < 0.4 ? 1 : 0);
      for (const [n, v] of [['c', C], ['x', X], ['y', Y], ['n', N]] as const) gl.uniform3fv(card.at(n), v.subarray(i * 3, i * 3 + 3));
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
  }
  const away = (i: number) => Math.hypot(C[i * 3] - data.eye[0], C[i * 3 + 1] - data.eye[1], C[i * 3 + 2] - data.eye[2]);
  const dots = pictures.slides.width / 4 / 5.2;
  Object.values(pictures).forEach((picture) => picture.close()); // the textures have them now
  const free = () => { textures.forEach((texture) => gl.deleteTexture(texture)); gl.deleteBuffer(corners); gl.deleteProgram(scene.program); gl.deleteProgram(card.program); };
  return { draw, free };
}
const SLOTTED = ['deep-water', 'meadow', 'tulip-velvet'];
