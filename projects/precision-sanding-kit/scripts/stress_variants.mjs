// Geometry for the stress analysis: runs index.html's own tool builder and .3mf exporter headless (node, no browser,
// no server) and writes build/stress/<variant>.stl plus build/stress/stress_variants.3mf (the page's X2D print settings,
// one object per variant). Regenerate after changing the page, then `make stress P=precision-sanding-kit/<variant>`.
//   node projects/precision-sanding-kit/scripts/stress_variants.mjs
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const here = dirname(fileURLToPath(import.meta.url));
const proj = join(here, "..");
const out = join(proj, "build", "stress");

// The variants (Mike, 2026-12-27): the same Flat 10 pad, three handle shapes. No embossed label: its tiny faces add
// mesh noise and false hot spots, not strength (the hang hole stays).
export const VARIANTS = {
  "f10-straight": { include_text: false, profile: "flat", dim: 10, handle_style: "straight", handle_bend_dir: "auto" },
  "f10-angled":   { include_text: false, profile: "flat", dim: 10, handle_style: "angled", handle_bend_dir: "pitch", handle_offset_side: "below", handle_angle: 20 },
  "f10-offset":   { include_text: false, profile: "flat", dim: 10, handle_style: "offset", handle_bend_dir: "pitch", handle_offset_side: "below", handle_offset: 18 },
};

// A stub that absorbs any DOM/UI call the page makes while loading.
const stub = new Proxy(function () {}, {
  get: (t, k) => (k === Symbol.toPrimitive ? () => "" : k === "then" ? undefined : stub),
  apply: () => stub, construct: () => stub, set: () => true,
});
const html = readFileSync(join(proj, "index.html"), "utf8");
const bundle = html.match(/<script id="x2dBundle" type="application\/json">([\s\S]*?)<\/script>/)[1];
const main = html.slice(html.indexOf("<script>", html.indexOf("x2dBundle")) + 8);
const code = main.slice(0, main.indexOf("</script>")) +
  "\n;globalThis.__api = { buildToolMesh, meshToBinarySTL, makeKitEntry, packKitOntoX2DPlates, generateBambu3mfBytes, state };";
const ctx = {
  console, Math, JSON, Date, Promise, Uint8Array, Uint16Array, Uint32Array, Float32Array, Float64Array, Int32Array, DataView, ArrayBuffer,
  TextEncoder, TextDecoder, Blob, CompressionStream, Response, URL, setTimeout, clearTimeout, crypto, structuredClone,
  window: stub, navigator: stub, localStorage: { getItem: () => null, setItem() {}, removeItem() {} }, location: { search: "", protocol: "file:" },
  requestAnimationFrame: () => 0, addEventListener() {}, matchMedia: () => stub, getComputedStyle: () => stub,
  document: new Proxy({}, { get: (t, k) => k === "getElementById" ? (id => id === "x2dBundle" ? { textContent: bundle } : stub) : stub }),
};
ctx.globalThis = ctx; ctx.self = ctx;
vm.createContext(ctx);
vm.runInContext(code, ctx, { filename: "index.html" });
const api = ctx.__api;

mkdirSync(out, { recursive: true });
const kit = [];
for (const [name, v] of Object.entries(VARIANTS)) {
  const entry = api.makeKitEntry(v, 1, name);
  entry.id = name; entry.code = name;
  const mesh = api.buildToolMesh(entry.cfg);
  writeFileSync(join(out, `${name}.stl`), Buffer.from(api.meshToBinarySTL(mesh)));
  kit.push(entry);
  console.log(`${name}.stl`);
}
// plate thumbnails need a real canvas: a 1x1 PNG instead (Studio does not care)
const PNG1 = Uint8Array.from(Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=", "base64"));
ctx.renderX2DPlateThumbnailPng = async () => PNG1;
const plates = api.packKitOntoX2DPlates(kit, {});
const res = await api.generateBambu3mfBytes(plates.map(p => p.items || p), api.state.slicing, "stress_variants");
writeFileSync(join(out, "stress_variants.3mf"), Buffer.from(res.bytes || res));
console.log(`stress_variants.3mf (${plates.length} plate(s); ${api.state.slicing.layer_height ?? ""} mm, ${api.state.slicing.wall_loops ?? ""} walls)`);
