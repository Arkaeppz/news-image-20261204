// Entry point for the make.fun news-image contest of Friday 4 December 2026.
//
// This is the v2.1 layout rebuild: the picture is the same verified day as
// v2, re-presented in a portrait card grid at the scale the judge reads.
//
// The entry is the picture in entry.png beside this file, drawn by draw.py
// at build time. This program's single job is to deliver those exact bytes
// to the grader's output path, unchanged on every run: the grader runs the
// program twice and expects byte-identical output.
//
// The grader's container takes the file at /output/entry.png. Outside that
// container, set MAKEFUN_OUTPUT_DIR to rehearse the same write locally:
//     mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Node 22, standard library only: no dependencies, no network access.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const BYTE_CAP = 1_048_576; // 1 MiB, the contest's file-size limit
const SIDE_CAP = 1024; // neither side of the picture may exceed this

const PNG_HEAD = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const JPEG_HEAD = [0xff, 0xd8];

function startsWith(bytes: Uint8Array, head: number[]): boolean {
  return head.every((b, i) => bytes[i] === b);
}

// The gate re-checks the file on its own; these warnings only name, on
// stderr, a picture that is already outside the published limits, so a
// broken build fails loudly here instead of silently at the gate.
function warningsFor(bytes: Buffer): string[] {
  const problems: string[] = [];
  if (bytes.length === 0) {
    return ["entry.png is empty"];
  }
  if (bytes.length > BYTE_CAP) {
    problems.push(`entry.png is ${bytes.length} bytes, over the ${BYTE_CAP}-byte cap`);
  }
  if (startsWith(bytes, PNG_HEAD)) {
    const width = bytes.readUInt32BE(16);
    const height = bytes.readUInt32BE(20);
    if (width > SIDE_CAP || height > SIDE_CAP) {
      problems.push(`entry.png is ${width}x${height}, over the ${SIDE_CAP}px side cap`);
    }
  } else if (!startsWith(bytes, JPEG_HEAD)) {
    problems.push("entry.png is neither a PNG nor a JPEG");
  }
  return problems;
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const picture = readFileSync(join(here, "entry.png"));
  for (const line of warningsFor(picture)) {
    process.stderr.write(line + "\n");
  }
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  writeFileSync(join(outDir, "entry.png"), picture);
}

main();
