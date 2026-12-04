// make.fun news-image entry: Friday 4 December 2026 in one image.
//
// The picture itself is entry.png beside this file; draw.py in this
// repository is the program that drew it. This entrypoint's whole job is
// to place those exact bytes at /output/entry.png, unchanged, every run:
// the grader runs the program twice and both runs must write the same bytes.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//     mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Node 22, standard library only. No dependencies, no network.

import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const JPEG_MAGIC = Buffer.from([0xff, 0xd8]);

function readU32BE(buf, off) {
  return buf.readUInt32BE(off);
}

function readU16BE(buf, off) {
  return buf.readUInt16BE(off);
}

// One line per gate limit the picture is past; none when it is within them.
// The gate checks the whole file besides, so passing here is no promise;
// it only names, on stderr, a picture that is already too big, too wide,
// too tall, or not a PNG or JPEG at all.
function pictureWarnings(data) {
  const out = [];
  if (data.length === 0) {
    return ["picture: empty file"];
  }
  if (data.length > MAX_BYTES) {
    out.push(`picture cap: ${data.length.toLocaleString("en-US")} bytes is past ${MAX_BYTES.toLocaleString("en-US")}`);
  }
  let width = null;
  let height = null;
  if (data.subarray(0, 8).equals(PNG_MAGIC)) {
    width = readU32BE(data, 16);
    height = readU32BE(data, 20);
  } else if (data.subarray(0, 2).equals(JPEG_MAGIC)) {
    let i = 2;
    while (i + 9 < data.length) {
      if (data[i] !== 0xff) {
        i += 1;
        continue;
      }
      const marker = data[i + 1];
      if (marker === 0xc0 || marker === 0xc1 || marker === 0xc2) {
        height = readU16BE(data, i + 5);
        width = readU16BE(data, i + 7);
        break;
      }
      if (marker === 0xd8 || marker === 0xd9 || (marker >= 0xd0 && marker <= 0xd7)) {
        i += 2;
      } else {
        i += 2 + readU16BE(data, i + 2);
      }
    }
    if (width === null) {
      return [...out, "picture: no JPEG frame header found"];
    }
  } else {
    return [...out, "picture: not a PNG or a JPEG"];
  }
  if (width > MAX_SIDE || height > MAX_SIDE) {
    out.push(`picture cap: ${width}x${height} is past ${MAX_SIDE}x${MAX_SIDE}`);
  }
  return out;
}

function main() {
  const here = dirname(fileURLToPath(import.meta.url));
  const data = readFileSync(join(here, "entry.png"));
  for (const line of pictureWarnings(data)) {
    process.stderr.write(line + "\n");
  }
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  writeFileSync(join(outDir, "entry.png"), data);
}

main();
