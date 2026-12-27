// Geometry for the stress analysis: runs index.html's own jar builder and .3mf exporter headless (node, no browser,
// no server) and writes build/stress/<variant>_{body,lid}.stl plus build/stress/<variant>.3mf (the page's X2D print
// settings). Regenerate after changing the page, then `make stress P=parametric-jar/<variant>-<part>`.
//   node projects/parametric-jar/scripts/stress_variants.mjs
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url));
const proj = join(here, "..");
const out = join(proj, "build", "stress");

// The variants (Mike, 2026-12-27): one jar, three closures. Pocket Jar size (56 x 30 inside), smooth wall: patterns
// are cut into the outside and add mesh noise, not strength.
const BASE = { preset: "v4_pocket", inner_d: 56, inner_h: 30, pattern: "smooth", lid_pattern: "match", insert_type: "none",
               include_coupon: false, lid_top: "flat" };
export const VARIANTS = {
  screw:   { ...BASE, closure: "screw", thread_starts: 3, thread_pitch: 3.0 },
  bayonet: { ...BASE, closure: "bayonet" },
  snap:    { ...BASE, closure: "snap" },
};

const stub = new Proxy(function () {}, {
  get: (t, k) => (k === Symbol.toPrimitive ? () => "" : k === "then" ? undefined : stub),
  apply: () => stub, construct: () => stub, set: () => true,
});
const html = readFileSync(join(proj, "index.html"), "utf8");
const bundle = html.match(/<script id="x2dBundle" type="application\/json">([\s\S]*?)<\/script>/)[1];
const main = html.slice(html.indexOf("<script>", html.indexOf("x2dBundle")) + 8);
const code = main.slice(0, main.indexOf("</script>")) +
  "\n;globalThis.__api = { state, deriveDims, buildJarMeshes, meshToBinaryStl, generateBambu3mfBytes };";
const ctx = {
  console, Math, JSON, Date, Promise, Uint8Array, Uint16Array, Uint32Array, Int32Array, Float32Array, Float64Array, DataView, ArrayBuffer,
  TextEncoder, TextDecoder, Blob, CompressionStream, Response, URL, setTimeout, clearTimeout, crypto, structuredClone,
  window: stub, navigator: stub, localStorage: { getItem: () => null, setItem() {}, removeItem() {} }, location: { search: "", protocol: "file:" },
  requestAnimationFrame: () => 0, addEventListener() {}, matchMedia: () => stub, getComputedStyle: () => stub,
  document: new Proxy({}, { get: (t, k) => k === "getElementById" ? (id => id === "x2dBundle" ? { textContent: bundle } : stub) : stub }),
};
ctx.globalThis = ctx; ctx.self = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx, { filename: "index.html" });
const api = ctx.__api;
ctx.renderPlateThumbnailPng = async () => null;           // needs a real canvas; Studio does not need it

mkdirSync(out, { recursive: true });
for (const [name, v] of Object.entries(VARIANTS)) {
  const s = { ...structuredClone(api.state), ...v };
  const d = api.deriveDims(s);
  const { body, lid } = api.buildJarMeshes(s, d, true, false);
  writeFileSync(join(out, `${name}_body.stl`), Buffer.from(api.meshToBinaryStl(body)));
  writeFileSync(join(out, `${name}_lid.stl`), Buffer.from(api.meshToBinaryStl(lid)));
  const res = await api.generateBambu3mfBytes(s);
  writeFileSync(join(out, `${name}.3mf`), Buffer.from(res.bytes));
  console.log(`${name}: body, lid, .3mf (${s.slicing.layer_height} mm, ${s.slicing.wall_loops} walls, ${s.slicing.infill_pct} % infill)`);
}
