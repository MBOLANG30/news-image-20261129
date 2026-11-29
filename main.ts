// The World in One Picture — Sunday 29 November 2026 (Node 22, stdlib only).
// The entry image is the entry.png beside this file, drawn by
// draw_frontpage.py from the verified news of the day. This program copies
// it to /output/entry.png (or MAKEFUN_OUTPUT_DIR outside the grader), then
// re-reads what it wrote and proves the copy is byte-identical to the
// source before it exits. It never deletes anything and never touches the
// network, so two runs write the same bytes.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

if (!existsSync(source)) {
  console.error(`main.ts: entry.png is missing next to main.ts`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

// Prove the copy: same bytes, a real PNG, inside the gate's limits.
const srcBytes = readFileSync(source);
const outBytes = readFileSync(target);
const srcHash = createHash('sha256').update(srcBytes).digest('hex');
const outHash = createHash('sha256').update(outBytes).digest('hex');
if (srcHash !== outHash) {
  console.error(`main.ts: copied entry.png does not match the source (${srcHash} vs ${outHash})`);
  process.exit(1);
}

const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng = pngMagic.every((v, i) => outBytes[i] === v);
const width = isPng ? outBytes.readUInt32BE(16) : 0;
const height = isPng ? outBytes.readUInt32BE(20) : 0;
if (!isPng || width < 1 || height < 1) {
  console.error(`main.ts: ${target} is not a readable PNG`);
  process.exit(1);
}
if (outBytes.length > 1048576 || width > 1024 || height > 1024) {
  console.error(
    `main.ts: entry.png is ${outBytes.length} bytes, ${width}x${height} px — past the 1 MiB / 1024x1024 gate`,
  );
  process.exit(1);
}

console.log(`main.ts: wrote ${target} (${outBytes.length} bytes, ${width}x${height} PNG, sha256 ${outHash})`);
