import { build } from './gl';

/**
 * Draws iPhone Duo while it opens or folds. The model is made here out of a few outlines, so there is nothing to
 * download for it. Before and after it moves, the page shows the pictures in Apple's frame, and the model stands
 * exactly where they do. Units: 3 to a point of the app, the scale of those pictures. The hinge is x = 0, the glass z = 0.
 *
 * The app stays where it is while the front half swings over. Both sides of that half are like frosted glass: they show
 * what lies behind them on the way from the eye, and the farther they are from it, the softer it gets.
 */
export const SECONDS = 3.3;
const W = 1487.5, H = 1065; // the width of one half, half the height
// The two pictures: their size, where the middle of the phone is, and the screen in them (left, top, width, height)
export const OPEN = { width: 2985, height: 2139, x: 1488.5, y: 1073.5, screen: [62, 70, 2853, 2007] };
export const CLOSED = { width: 1531, height: 2138, x: 779.5, y: 1072.5, screen: [77, 56, 1398, 2034] };
const portion = ({ width, height, screen: [x, y, w, h] }: typeof OPEN) => [x / width, y / height, w / width, h / height];

const VERTEX = `#version 300 es
in vec4 a; in vec4 b; uniform mat4 pose; uniform vec4 look; uniform float flip, near; out vec3 on, own, n; out float even; flat out int part;
void main() {
  part = int(a.w + .5); even = b.w; vec3 f = vec3(flip, 1, 1); own = a.xyz * f; vec4 q = pose * vec4(own, 1); on = q.xyz; n = mat3(pose) * (b.xyz * f);
  float w = 1. - q.z * near; gl_Position = vec4(q.xy * look.xy + look.zw * w, -q.z / 3000., w);
}`;
const FRAGMENT = `#version 300 es
precision highp float;
in vec3 on, own, n; in float even; flat in int part; out vec4 o;
uniform sampler2D open, outer, softOpen, softOuter; uniform vec4 area, front; uniform float near, blur, dark, swing, old, dots; uniform vec3 hinge; uniform mat4 pose;
float cover(float d) { return clamp(.5 - d / max(fwidth(d), 1e-3), 0., 1.); }
float bump(float x, float at, float w) { x = (x - at) / w; return exp(-x * x); }
float grain(vec2 p) { float s = max(1., 2. / max(fwidth(p.y), .01)); p = floor(p / 2.); return clamp(s - .5, 0., 1.) * (fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453) - .5); }
// a corner that starts bending early, as Apple draws them. e: where it starts
float corner(vec2 q, float e) { q += e; return min(q.x, q.y) > 0. ? pow(pow(q.x / e, 2.57) + pow(q.y / e, 2.57), .3891) * e - e : max(q.x, q.y) - e; }
float inner(vec2 p, vec2 size, float e) { return corner(abs(p) - size, e); }
// the outer side is nearly square at the hinge and round at the free side
float outside(vec2 p, float x0, float x1, float h, float tight, float e) {
  float y = abs(p.y) - h; vec2 q = vec2(x0 - p.x, y) + tight;
  return max(length(max(q, 0.)) + min(max(q.x, q.y), 0.) - tight, corner(vec2(p.x - x1, y), e));
}
// polished steel in a white room. bend: how much of the rail is seen edge on
vec3 steel(vec3 r, float level, float bend) {
  float a = degrees(acos(clamp(r.z, -1., 1.))), up = r.y / max(length(r.xy), 1e-3), t = clamp((a - 24.) / 60., 0., 1.);
  float side = mix(mix(.96, .74, t), mix(.62, .98, sqrt(t)), smoothstep(.2, .9, up));
  float c = mix(.26, .05, bend); c = mix(c, side, smoothstep(17., 26., a));
  c = mix(c, .28, smoothstep(82., 90., a)); c = mix(c, mix(.22, .13, bend), smoothstep(88., 125., a)); c = mix(c, .42, smoothstep(150., 176., a));
  float f = mix(.94, .8, smoothstep(20., 80., a)) - .62 * bump(a, 103., 9.) + .1 * smoothstep(110., 150., a) - .5 * smoothstep(150., 176., a); // the even part of the rail
  c = mix(c, f, level);
  float el = degrees(atan(r.y, r.z)), h = smoothstep(44., 48., el) * (1. - .98 * smoothstep(60., 118., el)); h = max(h, smoothstep(138., 150., el)); // the dark line of the ceiling, on the corners
  c = mix(c, .03, h * bend * step(0., r.y)); c *= 1. - .3 * bend * smoothstep(.2, 1., -r.y);
  c *= 1. - .42 * (1. - bend) * (1. - level) * smoothstep(.35, 1., 2. * abs(r.x * r.y) / max(dot(r.xy, r.xy), 1e-4)); // the corners see less of the room
  return c * vec3(1, .992, .972);
}
// Both pictures of the app by the place on the open phone, sharp or out of focus. The hole of the front camera is in the glass
const vec2 HOLE = vec2(1295.5, 873.5);
vec2 onOpen(vec2 p) { return vec2(p.x / 2853. + .5, .5 - p.y / 2007.); }
vec2 onFront(vec2 p) { return vec2((p.x - 41.25) / 1398., .5 - (p.y + .5) / 2034.); }
vec3 opened(vec2 p, float lod) { return textureLod(softOpen, onOpen(p), lod).rgb; }
vec3 closed(vec2 p, float lod) { return textureLod(softOuter, onFront(p), lod).rgb; }
// the editor on its way from the front screen (old = 1) to the open one (0). The same rows lie on each other all the way: way is from the open to the closed place
vec3 editor(vec2 p, float lod) {
  if (old <= 0. || p.x < 0.) return opened(p, lod);
  float x = p.x - 26. * old; vec2 way = x > 1162. ? vec2(12.8, p.y > 330. ? -141. : p.y > 60. ? 19. : -14.) : vec2(mix(39.8, 12.8, clamp((x - 172.) / 736., 0., 1.)), 320.);
  vec2 a = p - old * way, b = p + (1. - old) * way; float share = max(old, smoothstep(-960., -1000., a.y)) * (1. - smoothstep(970., 1010., b.y) * step(old, .999));
  return mix(opened(a, lod), closed(b, lod), share);
}
vec3 soft(vec2 p, float r, float x0, float x1) { // out of focus by r units
  vec3 c = vec3(0); float lod = max(0., log2(r * dots / 3.));
  for (int i = 0; i < 36; i++) { float k = float(i), d = sqrt((k + .5) / 36.) * r; vec2 q = p + vec2(cos(k * 2.39996), sin(k * 2.39996)) * d; q.x = clamp(q.x, x0 + d * .3, x1 - d * .3); vec3 s = editor(q, lod); c += s * s; }
  return sqrt(c / 36.);
}
void main() {
  vec3 v = normalize(vec3(-on.xy * near, 1. - on.z * near)), m = normalize(n), r = reflect(-v, m); if (dot(m, v) < 0.) r = reflect(-v, -m);
  // what the eye meets behind this point, on the plane of the open screen, and how far the glass is from it
  vec2 behind = on.xy * (1. - hinge.z * near) / (1. - on.z * near) - hinge.xy; float away = abs(own.x) * sin(swing);
  float bend = smoothstep(.45, .85, 1. - abs(pose[2][2])), x = abs(own.x), graze = pow(1. - abs(dot(m, v)), 5.);
  vec3 c = vec3(0);
  if (part == 0 || part == 7) {
    c = steel(r, even, bend);
    if (part == 0) { // the antenna breaks
      float s = min(min(abs(x - 280.), abs(x - 1210.)) + step(own.y, 1020.) * 1e3, min(abs(x - 517.), abs(x - 964.)) + step(-own.y, 1020.) * 1e3);
      s = min(s, abs(abs(own.y) - 787.) + step(x, 1450.) * 1e3); c = mix(c, mix(vec3(.7, .69, .665), c, .45), cover(s - 12.));
    } else if (x > 1450.) c = mix(c, mix(vec3(.97, .965, .95), vec3(.64, .62, .565), cover(abs(own.y - 289.5) - 146.)), 1. - bend);
  } else if (part == 1 || part == 2) {
    float i = -inner(own.xy, vec2(${W}, ${H}), 280.), s = inner(own.xy, vec2(1426.5, 1003.5), 200.);
    float tall = smoothstep(-40., 40., (${H}. - abs(own.y)) - (${W} - x)); // 0 along the top and bottom, 1 along the sides
    float ring = mix(.206 + .12 * bump(i, 27., 6.) - .07 * bump(i, 21.5, 2.5), .206 + .2 * bump(i, 20.5, 5.), tall) + grain(own.xy) * .03;
    c = ring * vec3(.985, 1., 1.02);
    // the small covers of the hinge, in the middle of the top and bottom edges
    float y = ${H}. - abs(own.y), lid = max(x - 99.5, 20. - y);
    c = mix(c, vec3(.13), cover(abs(lid) - 1.2) * .7); c = mix(c, vec3(.15, .152, .156), cover(max(abs(x - 92.) - 5.5, 24. - y)) * .55);
    c += .07 * cover(max(abs(x - 92.) - 5.5, abs(y - 34.) - 1.6)) + .05 * cover(max(x - 84., abs(y - 25.) - 1.2));
    c = mix(vec3(.105), c, smoothstep(14.5, 18.5, i)); c = mix(c, vec3(.1), cover(max(x - 9., y - 20.)));
    c = mix(c, vec3(.008), 1. - smoothstep(6.5, 11., s));
    vec2 uv = vec2((own.x + 1426.5) / 2853., .5 - own.y / 2007.); vec3 ui;
    if (part == 1) { // in the shadow of the half above it
      float edge = own.x - 1487. * cos(swing) * (1. - hinge.z * near) / (1. - (hinge.z + 1487. * sin(swing)) * near);
      ui = texture(open, area.xy + uv * area.zw).rgb * (1. - .3 * step(cos(swing), .9999) * smoothstep(1.7, 1.2, swing) * exp(-max(edge, 0.) / (60. + 260. * sin(swing))));
    } else {
      float u = clamp(uv.x * 2., 0., 1.), far = max(min(.1 * away, 90.), blur);
      ui = far < 1.5 ? texture(open, area.xy + uv * area.zw).rgb : soft(behind, far, -1424., -4.);
      ui *= mix(1., mix(.02, .97, smoothstep(.03, .74, u)), dark);
    }
    c = mix(c, ui, cover(s)); c += graze * .25;
  } else if (part == 3) c = vec3(.055) + .06 * max(m.y, 0.);
  else if (part == 4) {
    float i = -outside(vec2(x, own.y), 7.25, 1464.25, 1042.5, 36., 256.), s = outside(vec2(x, own.y + .5), 41.25, 1439.25, 1017., 26., 215.);
    vec3 edge = vec3(.86, .94, 1.1) * (.16 * max(0., 1. - i / 15.) + .19 * bump(i, 2., 1.3));
    c = mix(mix(steel(r, 1., 0.), vec3(.24), step(45., x)), edge, cover(-i)); c *= 1. - .75 * cover(abs(i + .6) - 1.);
    vec3 ui = texture(outer, front.xy + onFront(vec2(x, own.y)) * front.zw).rgb;
    if (swing > 0.) { // the front screen turns into a window
      float far = min(.055 * away, 44.), over = smoothstep(.0, 1., (abs(behind.y) - 1003.) / (20. + far)), u = x / 1487.;
      vec3 seen = soft(behind, far, 36., 1439.) * (1. - .92 * over);
      seen *= 1. - smoothstep(.15, 1.5, swing) * (.12 + .5 * u * u); seen *= 1. - .8 * smoothstep(1.15, 1.55, swing);
      ui = mix(ui, seen, smoothstep(0., .02, swing) * smoothstep(54., 56., distance(vec2(x, own.y), HOLE)));
    }
    c = mix(c, ui, cover(s)); c += graze * .3 * step(0., i);
  } else if (part == 5) c = vec3(.965, .96, .945) * (.88 + .1 * m.y + .06 * max(m.z, 0.));
  else if (part == 6) { // satin, along the hinge
    vec2 q = abs(own.xy - vec2(12.5, 0)) - vec2(47.5, 1041.) + 26.; float t = 26. - length(max(q, 0.)) - min(max(q.x, q.y), 0.); // from its edge
    c = vec3(.36 + .41 * bump(t, 6.5, 2.6) + .4 * smoothstep(13., 29., t) + grain(own.xy) * .1) * vec3(1, .985, .94);
  } else if (part == 8) c = steel(r, 1., 1.) * .95;
  else c = vec3(.02, .02, .03) + graze * .3;
  o = vec4(clamp(c + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255., 0., 1.), 1); // rounds up or down by chance, so dark areas have no steps
}`;

/**
 * Makes the blurred copies of a screen, each half the size of the one before and all of them as smooth as a lens would
 * draw them. The mipmaps of the graphics driver are plain averages of squares, and enlarged they look like it.
 * The first copy is the screen alone: what is near the frame or the camera is filled with what is beside it.
 */
const PLAIN = '#version 300 es\nvoid main() { gl_Position = vec4(vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1., 0, 1); }';
const BLUR = `#version 300 es
precision highp float;
uniform sampler2D from; uniform vec4 area; uniform vec2 size, box; uniform float first, tight; out vec4 o;
void main() {
  vec2 uv = gl_FragCoord.xy / size;
  if (first > 0.) {
    vec2 q = (uv - .5) * box; float e = q.x < 0. ? tight : 215.; vec2 k = box / 2. - e, d = abs(q) - k;
    d = min(d.x, d.y) > 0. ? d * min(1., (e - 6.) / length(d)) : min(d, vec2(e - 4.)); q = sign(q) * (k + d);
    bool hole = tight < 100. && distance(q, vec2(555.25, -874.)) < 62.;
    o = vec4(hole ? vec3(1) : textureLod(from, area.xy + (q / box + .5) * area.zw, 0.).rgb, 1); return;
  }
  vec2 dot1 = 1. / vec2(textureSize(from, 0)); vec4 at = vec4(-2.768, -.917, .917, 2.768), much = vec4(.113, .387, .387, .113); vec3 c = vec3(0);
  for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { vec3 s = textureLod(from, uv + vec2(at[i], at[j]) * dot1, 0.).rgb; c += s * s * much[i] * much[j]; }
  o = vec4(sqrt(c), 1);
}`;
const COPIES = 6;

/** Points and normals of everything, in one buffer: x y z part, nx ny nz even. */
function model() {
  const points: number[] = [], faces: number[] = [];
  const add = (x: number, y: number, z: number, part: number, a: number, b: number, c: number, even = 0) => points.push(x, y, z, part, a, b, c, even) / 8 - 1;
  type Rim = { x: number; y: number; a: number; b: number; hinge: boolean }[]; // a point, the way out of it, and if it faces the hinge
  /** `far` corners bend the way `corner` in the shader does, the ones at the hinge are round. */
  const outline = (x0: number, x1: number, y0: number, y1: number, near: number, far: number, steps = 26): Rim => {
    const rim: Rim = [], round = (cx: number, cy: number, from: number, r: number, soft: boolean) => {
      const count = soft ? steps : 6;
      for (let i = 0; i <= count; i++) {
        const t = ((from + (90 * i) / count) * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t), p = soft ? 2 / 2.57 : 1, bent = (v: number, p: number) => (Math.abs(v) < 1e-9 ? 0 : Math.sign(v) * Math.abs(v) ** p);
        const a = bent(c, 2 - p), b = bent(s, 2 - p), l = Math.hypot(a, b);
        rim.push({ x: cx + r * bent(c, p), y: cy + r * bent(s, p), a: a / l, b: b / l, hinge: c < -1e-9 });
      }
    };
    round(x1 - far, y1 - far, 0, far, far > 60); round(x0 + near, y1 - near, 90, near, false); round(x0 + near, y0 + near, 180, near, false); round(x1 - far, y0 + far, 270, far, far > 60);
    rim.push(rim[0]);
    return rim;
  };
  /** The outline drawn in by `inset` at every step, z and the slope with it. `tight`: how much of the inset there is at the hinge. */
  const skin = (part: number, rim: Rim, tight: number, rows: number[][]) => {
    const made = rows.map(([inset, z, out, along, even]) => rim.map(({ x, y, a, b, hinge }) => { return add(x - a * inset * (hinge ? tight : 1), y - b * inset, z, part, a * out, b * out, along, even); }));
    for (let i = 1; i < made.length; i++) for (let k = 0; k < rim.length - 1; k++) { const [p, q] = [made[i - 1], made[i]]; faces.push(p[k], p[k + 1], q[k], q[k], p[k + 1], q[k + 1]); }
  };
  const lid = (part: number, rim: Rim, tight: number, inset: number, z: number, way: number, even = 0) => {
    const row = rim.map(({ x, y, a, b, hinge }) => { return add(x - a * inset * (hinge ? tight : 1), y - b * inset, z, part, 0, 0, way, even); }), xs = rim.map(({ x }) => x), ys = rim.map(({ y }) => y);
    const middle = add((Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2, z, part, 0, 0, way, even);
    for (let k = 0; k < row.length - 1; k++) faces.push(middle, row[k], row[k + 1]);
  };
  const arc = (inset: number, z: number, deep: number, tall: number, from: number, to: number, steps = 9) => Array.from({ length: steps + 1 }, (_, i) => {
    const t = ((from + ((to - from) * i) / steps) * Math.PI) / 180, c = Math.cos(t), s = Math.sin(t), l = Math.hypot(c / deep, s / tall); return [inset + deep * (1 - c), z + tall * s, c / deep / l, s / tall / l, 0];
  });
  const groups: Record<string, [number, number]> = {}, group = (name: string, make: () => void) => { const from = faces.length; make(); groups[name] = [from, faces.length - from]; };
  const plate = outline(0, W, -H, H, 15, 280);
  const half = (inside: number, back: number) => {
    skin(0, plate, 0.35, arc(0, -28, 14, 20, 90, 0)); skin(0, plate, 0.35, [[0, -28, 1, 0, 1], [0, -74, 1, 0, 1]]); skin(0, plate, 0.12, arc(0, -74, 23, 23, 0, -90));
    skin(3, plate, 0, [[13, -12, 1, 0, 0], [13, 0, 1, 0, 0]]); lid(inside, plate, 0, 13, 0, 1); lid(back, plate, 0.12, 23, -97, -1);
  };
  group('left', () => half(2, 4));
  group('right', () => {
    half(1, 5);
    const key = (x0: number, x1: number, y0: number, y1: number) => { const rim = outline(x0, x1, y0, y1, 5, 5); skin(7, rim, 1, [[3, -33, 0.5, 0.87, 0], [0, -36, 1, 0, 1], [0, -66, 1, 0, 1], [3, -69, 0.5, -0.87, 0]]); lid(7, rim, 1, 3, -33, 1, 1); };
    key(672, 868, H - 12, H + 8); key(914, 1110, H - 12, H + 8); key(W - 12, W + 9, 121, 458);
    // the cameras stand on a step of the glass
    const step = outline(W - 990, W - 20, H - 510, H - 45, 232, 232, 24).map((p) => ({ ...p, hinge: false }));
    skin(5, step, 1, [[0, -96, 0.5, -0.87, 0], [36, -160, 0.6, -0.8, 0], [40, -163, 0.2, -0.98, 0]]); lid(5, step, 1, 40, -163, -1);
    for (const x of [W - 195, W - 490]) {
      const round: Rim = Array.from({ length: 49 }, (_, i) => { const t = (i / 24) * Math.PI, a = Math.cos(t), b = Math.sin(t); return { x: x + 147 * a, y: H - 280 + 147 * b, a, b, hinge: false }; });
      skin(8, round, 1, [[0, -160, 1, 0, 1], [0, -194, 1, 0, 1], [5, -199, 0.5, -0.87, 0], [16, -199, 0, -1, 0]]); lid(9, round, 1, 16, -197, -1);
    }
  });
  group('spine', () => { const rim = outline(-35, 12, 24 - H, H - 24, 26, 4).map((p) => ({ ...p, hinge: false })); skin(6, rim, 1, arc(0, 58, 16, 16, 90, 0, 5)); skin(6, rim, 1, [[0, 58, 1, 0, 1], [0, -58, 1, 0, 1]]); lid(6, rim, 1, 16, 74, 1); lid(6, rim, 1, 0, -58, -1); });
  return { points: new Float32Array(points), faces: new Uint16Array(faces), groups };
}

const between = (a: number, b: number, t: number) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
/**
 * Where everything is, `t` seconds after the start. swing: how far the front half has turned over, from 0 to half a turn.
 * x: of the hinge. z: how far the phone moves away, so the half that comes near stays in view. near: 1 / the distance of
 * the eye. pull: from the scale of the closed picture to that of the open one. old: how much of the editor is still laid
 * out as on the front screen.
 */
export function pose(t: number) {
  const share = between(0.1, 2.85, t) ** 1.25, swing = Math.PI * share; // it takes its time while there is something to see through the glass
  return {
    swing, x: (-W / 2) * (1 - between(0.3, 1, share)), z: -0.25 * W * Math.sin(swing), near: between(0.1, 0.55, t) * (1 - between(2.7, 3.15, t)) / 11000, pull: between(0.3, 0.95, share),
    old: 1 - between(0.12, 1.1, swing), dark: 1 - between(2.2, 2.8, t), blur: 95 * (1 - between(2.4, 3.1, t)),
  };
}

export async function fold(gl: WebGL2RenderingContext, pictures: { open: ImageBitmap; outer: ImageBitmap }) {
  const breath = () => new Promise((done) => setTimeout(done)); // one job at a time, so the page stays quick
  const beside = gl.getExtension('KHR_parallel_shader_compile');
  const { program, at, check } = build(gl, VERTEX, FRAGMENT, ['a', 'b'], false), blur = build(gl, PLAIN, BLUR, [], false);
  for (const one of [program, blur.program]) while (beside && !gl.isContextLost() && !gl.getProgramParameter(one, beside.COMPLETION_STATUS_KHR)) await new Promise((done) => setTimeout(done, 12));
  check(); blur.check(); await breath();
  const { points, faces, groups } = model(), buffers = [gl.createBuffer(), gl.createBuffer()];
  gl.bindBuffer(gl.ARRAY_BUFFER, buffers[0]); gl.bufferData(gl.ARRAY_BUFFER, points, gl.STATIC_DRAW);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buffers[1]); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, faces, gl.STATIC_DRAW);
  for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, i * 16); }
  const sharp = gl.getExtension('EXT_texture_filter_anisotropic'), textures: WebGLTexture[] = [], dots = pictures.open.height / OPEN.height; // of the picture, to a unit
  for (const [unit, picture] of [pictures.open, pictures.outer].entries()) {
    await breath();
    const texture = gl.createTexture()!; textures.push(texture);
    gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, picture); picture.close();
    gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (sharp) gl.texParameteri(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  }
  const target = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, target); gl.useProgram(blur.program);
  for (const [i, { shape, tight }] of [{ shape: OPEN, tight: 215 }, { shape: CLOSED, tight: 26 }].entries()) {
    await breath();
    const unit = 2 + i, texture = gl.createTexture()!, [, , w, h] = shape.screen, size = [w, h].map((v) => Math.round(v * dots)), level = (name: GLenum, value: number) => gl.texParameteri(gl.TEXTURE_2D, name, value);
    textures.push(texture); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, texture); gl.texStorage2D(gl.TEXTURE_2D, COPIES, gl.RGB10_A2, size[0], size[1]); // 10 bits, for the dark areas
    level(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); level(gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); level(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.uniform4fv(blur.at('area'), portion(shape)); gl.uniform2f(blur.at('box'), w, h); gl.uniform1f(blur.at('tight'), tight);
    for (let k = 0; k < COPIES; k++) {
      const [x, y] = size.map((v) => Math.max(1, v >> k));
      if (k) { level(gl.TEXTURE_BASE_LEVEL, k - 1); level(gl.TEXTURE_MAX_LEVEL, k - 1); } // reads one copy, draws the next
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, k);
      gl.viewport(0, 0, x, y); gl.uniform2f(blur.at('size'), x, y); gl.uniform1f(blur.at('first'), k ? 0 : 1); gl.uniform1i(blur.at('from'), k ? unit : i);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    level(gl.TEXTURE_BASE_LEVEL, 0); level(gl.TEXTURE_MAX_LEVEL, COPIES - 1);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(target); gl.deleteProgram(blur.program);
  await breath();
  gl.useProgram(program); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
  gl.uniform1i(at('open'), 0); gl.uniform1i(at('outer'), 1); gl.uniform4fv(at('area'), portion(OPEN)); gl.uniform4fv(at('front'), portion(CLOSED)); gl.uniform1f(at('dots'), dots); gl.uniform1i(at('softOpen'), 2); gl.uniform1i(at('softOuter'), 3);

  /** `x`, `y`: where the middle of the phone is, `width`, `height`: of the canvas, all in units */
  function draw(p: ReturnType<typeof pose>, x: number, y: number, width: number, height: number) {
    if (gl.isContextLost()) return;
    gl.viewport(0, 0, gl.canvas.width, gl.canvas.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniform4f(at('look'), 2 / width, 2 / height, (2 * x) / width - 1, 1 - (2 * y) / height);
    for (const name of ['near', 'blur', 'dark', 'swing', 'old'] as const) gl.uniform1f(at(name), p[name]);
    gl.uniform3f(at('hinge'), p.x, 0, p.z);
    const put = (name: string, angle: number, flip = 1, back = 0) => {
      const c = Math.cos(angle), s = Math.sin(angle);
      gl.uniformMatrix4fv(at('pose'), false, [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0, p.x - back * c, 0, p.z - back * s, 1]); gl.uniform1f(at('flip'), flip);
      gl.drawElements(gl.TRIANGLES, groups[name][1], gl.UNSIGNED_SHORT, groups[name][0] * 2);
    };
    put('right', 0); put('left', p.swing + Math.PI, -1);
    put('spine', p.swing / 2, 1, 34 * Math.sin(p.swing / 2) ** 2); // it goes behind the two halves
  }
  const free = () => { textures.forEach((texture) => gl.deleteTexture(texture)); buffers.forEach((buffer) => gl.deleteBuffer(buffer)); gl.deleteProgram(program); };
  return { draw, free };
}
