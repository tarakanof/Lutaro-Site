/** What both canvases of the home page need: a context, a program, a picture as the browser would pick it, and the colors of the renders. */
export const context = (canvas: HTMLCanvasElement, solid = false) =>
  canvas.getContext('webgl2', { alpha: true, antialias: solid, depth: solid, premultipliedAlpha: true, powerPreference: solid ? 'default' : 'low-power' });

/** `wait: false` leaves the check for errors to the caller, so the compiler can work beside the page. */
export function build(gl: WebGL2RenderingContext, vertex: string, fragment: string, inputs = ['a'], wait = true) {
  const program = gl.createProgram()!;
  const parts = ([[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]] as const).map(([type, code]) => {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, code); gl.compileShader(shader); gl.attachShader(program, shader);
    return shader;
  });
  const check = () => parts.forEach((shader) => { if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(shader) ?? 'shader'); });
  if (wait) check();
  inputs.forEach((name, i) => gl.bindAttribLocation(program, i, name)); gl.linkProgram(program);
  const places = new Map<string, WebGLUniformLocation | null>();
  return { program, check, at: (name: string) => { if (!places.has(name)) places.set(name, gl.getUniformLocation(program, name)); return places.get(name)!; } };
}

/** The browser picks format and size, as it does for any picture on the page. */
export async function fetchPicture(sets: string[], width: number) {
  const picture = document.createElement('picture'), img = new Image();
  const types = ['image/avif', 'image/webp'];
  if (sets.length > 1) sets.forEach((set, i) => picture.append(Object.assign(document.createElement('source'), { type: types[i], srcset: set, sizes: `${width}px` })));
  picture.append(img);
  img.fetchPriority = 'low';
  if (sets.length === 1) img.src = sets[0];
  return bitmap(img);
}
export async function bitmap(img: HTMLImageElement) {
  await img.decode().catch(() => new Promise((done, fail) => { if (img.complete && img.naturalWidth) done(0); else { img.onload = done; img.onerror = fail; } }));
  return createImageBitmap(img, { premultiplyAlpha: 'none' });
}

export const COLOR = `
vec3 light(vec3 c) { return mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }
vec3 screen(vec3 c) { c = clamp(c, 0., 1.); return mix(c * 12.92, 1.055 * pow(c, vec3(1. / 2.4)) - .055, step(.0031308, c)); }
// Khronos PBR Neutral, the view the renders use
vec3 neutral(vec3 c) {
  float x = min(c.r, min(c.g, c.b)), o = x < .08 ? x - 6.25 * x * x : .04; c -= o;
  float p = max(c.r, max(c.g, c.b)); if (p < .76) return c;
  float n = 1. - .0576 / (p - .52); c *= n / p; return mix(c, vec3(n), 1. - 1. / (.15 * (p - n) + 1.));
}
`;
