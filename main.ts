// main.ts — copies entry.png to the output directory, byte for byte.
// Node 22, standard library only. Checks first that entry.png is a PNG of
// at most 1 MiB and exactly 1024x1024 pixels.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");

const MAX_BYTES = 1024 * 1024;
const EXPECTED = 1024;

const size = statSync(src).size;
if (size > MAX_BYTES) {
  throw new Error(`entry.png is ${size} bytes, over the 1 MiB cap`);
}

const head = readFileSync(src).subarray(0, 24);
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
for (let i = 0; i < PNG_SIGNATURE.length; i++) {
  if (head[i] !== PNG_SIGNATURE[i]) {
    throw new Error("entry.png does not start with the PNG signature");
  }
}
// IHDR width and height are big-endian uint32 at bytes 16..24.
const width = head.readUInt32BE(16);
const height = head.readUInt32BE(20);
if (width !== EXPECTED || height !== EXPECTED) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(src, dest);
console.log(`copied entry.png (${size} bytes, ${width}x${height}) to ${dest}`);
