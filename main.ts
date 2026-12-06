// news-image-20261206 v6 — the graded program.
//
// The picture is the entry: render.py drew it at build time (Pillow +
// DejaVu) and it is committed next to this file as entry.png. This program
// only carries that committed picture into the directory the grader names,
// then re-checks the gate's picture limits and reports them.
//
// The grader runs this program twice with no network and wants the same
// bytes both times. Copying fixed bytes is deterministic by construction.
// The picture is located from this file's own path, never from the working
// directory, and the destination comes from MAKEFUN_OUTPUT_DIR (or
// /output). Nothing is ever deleted here — the output file is written, and
// the output directory itself is left alone.

import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const LIMIT_BYTES = 1024 * 1024;
const LIMIT_SIDE = 1024;
const PNG_HEAD = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const pictureUrl = new URL("./entry.png", import.meta.url);
const bytes = readFileSync(pictureUrl);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");
// The grader may hand us a fresh output directory that does not exist yet; create it before writing.
process.getBuiltinModule("node:fs").mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);
console.log(`wrote ${target} (${bytes.length} bytes)`);

// Local heads-up against the gate's picture limits: the sealed gate checks
// the whole file itself, so this only surfaces a problem early. It reads
// the size, the PNG signature and the width/height out of the IHDR chunk.
const problems = checkLimits(bytes);
for (const p of problems) {
  console.error(`main.ts: ${p}`);
}
if (problems.length === 0) {
  console.log("picture limits: ok");
}

function checkLimits(buf) {
  const found = [];
  if (buf.length > LIMIT_BYTES) {
    found.push(
      `entry.png is ${buf.length.toLocaleString("en-US")} bytes, ` +
        `over the ${LIMIT_BYTES.toLocaleString("en-US")} cap`
    );
  }
  const looksPng =
    buf.length >= 24 &&
    PNG_HEAD.every((v, i) => buf[i] === v) &&
    buf.toString("ascii", 12, 16) === "IHDR";
  if (!looksPng) {
    found.push("entry.png does not start like a PNG I can read");
    return found;
  }
  const w = buf.readUInt32BE(16);
  const h = buf.readUInt32BE(20);
  if (w > LIMIT_SIDE || h > LIMIT_SIDE) {
    found.push(
      `entry.png is ${w}x${h}, over the ${LIMIT_SIDE}x${LIMIT_SIDE} cap`
    );
  }
  return found;
}
