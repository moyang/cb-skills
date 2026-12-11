#!/usr/bin/env node
/**
 * render_svg.mjs — Deterministic SVG -> high-DPI PNG renderer + dual (all-ink + structural-ink) pixel analyzer.
 * Primary backend: @resvg/resvg-js (local node_modules) with explicit Times New Roman, Arial/Helvetica,
 * Palatino, and Consolas system font mapping.
 * Fallback backend: Inkscape CLI if resvg is unavailable.
 *
 * Usage:
 *   node render_svg.mjs <input.svg> [output.png] [--scale 2] [--width N] [--bg #ffffff] [--metrics]
 *                       [--crop x0,y0,x1,y1] [--thumb thumb.png] [--pdf out.pdf]
 */
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

function parseArgs(argv) {
  const args = {
    input: null, output: null, scale: 2, width: null, bg: '#ffffff',
    metrics: false, crop: null, thumb: null, pdf: null,
  };
  const pos = [];
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--scale' && argv[i + 1]) { args.scale = parseFloat(argv[++i]); }
    else if (a === '--width' && argv[i + 1]) { args.width = parseInt(argv[++i], 10); }
    else if (a === '--bg' && argv[i + 1]) { args.bg = argv[++i]; }
    else if (a === '--crop' && argv[i + 1]) {
      const parts = argv[++i].split(',').map((s) => parseFloat(s.trim()));
      if (parts.length === 4 && parts.every((n) => Number.isFinite(n))) {
        args.crop = parts;
      }
    }
    else if (a === '--thumb' && argv[i + 1]) { args.thumb = argv[++i]; }
    else if (a === '--pdf' && argv[i + 1]) { args.pdf = argv[++i]; }
    else if (a === '--metrics') { args.metrics = true; }
    else if (a === '-h' || a === '--help') {
      console.log('Usage: node render_svg.mjs <input.svg> [output.png] [--scale 2] [--width N] [--bg #ffffff] [--metrics] [--crop x0,y0,x1,y1] [--thumb thumb.png] [--pdf out.pdf]');
      process.exit(0);
    } else {
      pos.push(a);
    }
  }
  args.input = pos[0];
  args.output = pos[1] || (args.input ? args.input.replace(/\.svg$/i, '.png') : null);
  return args;
}

function parseSvgViewBox(svgStr) {
  const m = svgStr.match(/<svg\b[^>]*\bviewBox\s*=\s*"([^"]+)"/i);
  if (m) {
    const p = m[1].trim().split(/[\s,]+/).map(Number);
    if (p.length === 4 && p.every(Number.isFinite) && p[2] > 0 && p[3] > 0) return p;
  }
  const wm = svgStr.match(/<svg\b[^>]*\bwidth\s*=\s*"([0-9.]+)/i);
  const hm = svgStr.match(/<svg\b[^>]*\bheight\s*=\s*"([0-9.]+)/i);
  return [0, 0, wm ? parseFloat(wm[1]) : 100, hm ? parseFloat(hm[1]) : 100];
}

function encodeRgbaToPng(rgba, width, height) {
  const crcTable = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    crcTable[n] = c >>> 0;
  }
  function crc32(buf) {
    let c = 0xffffffff;
    for (let i = 0; i < buf.length; i++) c = crcTable[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  }
  function chunk(type, data) {
    const out = Buffer.alloc(12 + data.length);
    out.writeUInt32BE(data.length, 0);
    out.write(type, 4, 4, 'ascii');
    data.copy(out, 8);
    out.writeUInt32BE(crc32(out.subarray(4, 8 + data.length)), 8 + data.length);
    return out;
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 6; // RGBA
  const stride = width * 4;
  const raw = Buffer.alloc((stride + 1) * height);
  for (let y = 0; y < height; y++) {
    raw[y * (stride + 1)] = 0; // filter None
    Buffer.from(rgba.buffer, rgba.byteOffset + y * stride, stride).copy(raw, y * (stride + 1) + 1);
  }
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  return Buffer.concat([sig, chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}

function cropRgbaByViewBox(rgba, fullW, fullH, viewBox, crop) {
  const [vx, vy, vw, vh] = viewBox;
  const [cx0, cy0, cx1, cy1] = crop;
  const sx = fullW / vw;
  const sy = fullH / vh;
  const px0 = Math.max(0, Math.min(fullW - 1, Math.floor((cx0 - vx) * sx)));
  const py0 = Math.max(0, Math.min(fullH - 1, Math.floor((cy0 - vy) * sy)));
  const px1 = Math.max(px0 + 1, Math.min(fullW, Math.ceil((cx1 - vx) * sx)));
  const py1 = Math.max(py0 + 1, Math.min(fullH, Math.ceil((cy1 - vy) * sy)));
  const cw = px1 - px0;
  const ch = py1 - py0;
  const sub = new Uint8Array(cw * ch * 4);
  for (let y = 0; y < ch; y++) {
    const srcOff = ((py0 + y) * fullW + px0) * 4;
    sub.set(rgba.subarray(srcOff, srcOff + cw * 4), y * cw * 4);
  }
  return { rgba: sub, width: cw, height: ch };
}

function findCrispFontFiles() {
  const candidates = process.platform === 'win32'
    ? [
        'C:\\Windows\\Fonts\\times.ttf',
        'C:\\Windows\\Fonts\\timesbd.ttf',
        'C:\\Windows\\Fonts\\timesi.ttf',
        'C:\\Windows\\Fonts\\timesbi.ttf',
        'C:\\Windows\\Fonts\\arial.ttf',
        'C:\\Windows\\Fonts\\arialbd.ttf',
        'C:\\Windows\\Fonts\\ariali.ttf',
        'C:\\Windows\\Fonts\\arialbi.ttf',
        'C:\\Windows\\Fonts\\pala.ttf',
        'C:\\Windows\\Fonts\\palab.ttf',
        'C:\\Windows\\Fonts\\palai.ttf',
        'C:\\Windows\\Fonts\\palabi.ttf',
        'C:\\Windows\\Fonts\\consola.ttf',
        'C:\\Windows\\Fonts\\consolab.ttf',
        'C:\\Windows\\Fonts\\cour.ttf',
      ]
    : [
        '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
        '/System/Library/Fonts/Supplemental/Times New Roman.ttf',
        '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf',
        '/System/Library/Fonts/Supplemental/Arial.ttf',
        '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
        '/System/Library/Fonts/Helvetica.ttc',
      ];
  return candidates.filter((p) => fs.existsSync(p));
}

function largestEmptyRectFraction(grid, rows, cols) {
  const heights = new Array(cols).fill(0);
  let maxArea = 0;
  let bestRect = null;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      heights[c] = grid[r][c] === 0 ? heights[c] + 1 : 0;
    }
    const stack = [];
    for (let c = 0; c <= cols; c++) {
      const h = c === cols ? 0 : heights[c];
      while (stack.length && heights[stack[stack.length - 1]] > h) {
        const height = heights[stack.pop()];
        const left = stack.length === 0 ? 0 : stack[stack.length - 1] + 1;
        const width = c - left;
        const area = height * width;
        if (area > maxArea) {
          maxArea = area;
          bestRect = { r0: r - height + 1, c0: left, r1: r, c1: c - 1 };
        }
      }
      stack.push(c);
    }
  }
  return { fraction: maxArea / Math.max(1, rows * cols), rect: bestRect };
}

function mapBoxPct(rect, cr0, cc0, ROWS, COLS) {
  if (!rect) return null;
  return {
    x0_pct: +(((cc0 + rect.c0) / COLS) * 100).toFixed(1),
    y0_pct: +(((cr0 + rect.r0) / ROWS) * 100).toFixed(1),
    x1_pct: +(((cc0 + rect.c1 + 1) / COLS) * 100).toFixed(1),
    y1_pct: +(((cr0 + rect.r1 + 1) / ROWS) * 100).toFixed(1),
  };
}

function computePixelMetrics(rgba, w, h) {
  let inkCount = 0;
  let structInkCount = 0;
  let minX = w, minY = h, maxX = -1, maxY = -1;
  const ROWS = 24, COLS = 24;
  const tileInk = Array.from({ length: ROWS }, () => new Array(COLS).fill(0));
  const tileStruct = Array.from({ length: ROWS }, () => new Array(COLS).fill(0));
  const tileTot = Array.from({ length: ROWS }, () => new Array(COLS).fill(0));
  const quadInk = [0, 0, 0, 0];
  const quadStruct = [0, 0, 0, 0];
  const quadTot = [0, 0, 0, 0];

  for (let y = 0; y < h; y++) {
    const tr = Math.min(ROWS - 1, Math.floor((y * ROWS) / h));
    const qy = y < h / 2 ? 0 : 2;
    for (let x = 0; x < w; x++) {
      const idx = (y * w + x) * 4;
      const tc = Math.min(COLS - 1, Math.floor((x * COLS) / w));
      const q = qy + (x < w / 2 ? 0 : 1);
      tileTot[tr][tc]++;
      quadTot[q]++;

      const a = rgba[idx + 3];
      if (a < 20) continue;
      const af = a / 255;
      const r = rgba[idx] * af + 255 * (1 - af);
      const g = rgba[idx + 1] * af + 255 * (1 - af);
      const b = rgba[idx + 2] * af + 255 * (1 - af);
      const lum = 0.299 * r + 0.587 * g + 0.114 * b;

      const isAny = (r < 248 || g < 248 || b < 248);
      // Structural ink: strokes, borders, and text glyphs (lum < 185), excluding light pastel box fills!
      const isStruct = lum < 185;

      if (isAny) {
        inkCount++;
        tileInk[tr][tc]++;
        quadInk[q]++;
        if (x < minX) minX = x;
        if (x > maxX) maxX = x;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
      if (isStruct) {
        structInkCount++;
        tileStruct[tr][tc]++;
        quadStruct[q]++;
      }
    }
  }

  if (maxX < minX) {
    return { width: w, height: h, empty: true };
  }

  const occAll = Array.from({ length: ROWS }, (_, r) =>
    Array.from({ length: COLS }, (_, c) => (tileInk[r][c] / Math.max(1, tileTot[r][c]) >= 0.008 ? 1 : 0))
  );
  const occStruct = Array.from({ length: ROWS }, (_, r) =>
    Array.from({ length: COLS }, (_, c) => (tileStruct[r][c] / Math.max(1, tileTot[r][c]) >= 0.008 ? 1 : 0))
  );

  let occAllTiles = 0;
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) occAllTiles += occAll[r][c];

  const cr0 = Math.floor((minY * ROWS) / h);
  const cr1 = Math.min(ROWS - 1, Math.floor((maxY * ROWS) / h));
  const cc0 = Math.floor((minX * COLS) / w);
  const cc1 = Math.min(COLS - 1, Math.floor((maxX * COLS) / w));
  const subRows = Math.max(1, cr1 - cr0 + 1);
  const subCols = Math.max(1, cc1 - cc0 + 1);

  const subAll = Array.from({ length: subRows }, (_, r) =>
    Array.from({ length: subCols }, (_, c) => occAll[cr0 + r][cc0 + c])
  );
  const subStruct = Array.from({ length: subRows }, (_, r) =>
    Array.from({ length: subCols }, (_, c) => occStruct[cr0 + r][cc0 + c])
  );

  let occStructSub = 0;
  for (let r = 0; r < subRows; r++) for (let c = 0; c < subCols; c++) occStructSub += subStruct[r][c];

  const dzCanvas = largestEmptyRectFraction(occAll, ROWS, COLS);
  const dzInner = largestEmptyRectFraction(subAll, subRows, subCols);
  const structDzInner = largestEmptyRectFraction(subStruct, subRows, subCols);
  const bboxW = maxX - minX + 1;
  const bboxH = maxY - minY + 1;

  const touchesEdge = {
    left: minX <= 1,
    right: maxX >= w - 2,
    top: minY <= 1,
    bottom: maxY >= h - 2,
  };

  return {
    width: w,
    height: h,
    empty: false,
    ink_ratio: +(inkCount / (w * h)).toFixed(4),
    struct_ink_ratio: +(structInkCount / (w * h)).toFixed(4),
    bbox_area_ratio: +((bboxW * bboxH) / (w * h)).toFixed(4),
    margins_pct: {
      left: +(minX / w * 100).toFixed(1),
      right: +((w - 1 - maxX) / w * 100).toFixed(1),
      top: +(minY / h * 100).toFixed(1),
      bottom: +((h - 1 - maxY) / h * 100).toFixed(1),
    },
    touches_edge: touchesEdge,
    tile_occupancy: +(occAllTiles / (ROWS * COLS)).toFixed(4),
    struct_tile_occupancy: +(occStructSub / (subRows * subCols)).toFixed(4),
    dead_zone_canvas: +dzCanvas.fraction.toFixed(4),
    dead_zone_inner: +dzInner.fraction.toFixed(4),
    dead_zone_inner_box_pct: mapBoxPct(dzInner.rect, cr0, cc0, ROWS, COLS),
    struct_dead_zone_inner: +structDzInner.fraction.toFixed(4),
    struct_dead_zone_box_pct: mapBoxPct(structDzInner.rect, cr0, cc0, ROWS, COLS),
    quadrant_struct_ink: {
      top_left: +(quadStruct[0] / Math.max(1, quadTot[0])).toFixed(4),
      top_right: +(quadStruct[1] / Math.max(1, quadTot[1])).toFixed(4),
      bottom_left: +(quadStruct[2] / Math.max(1, quadTot[2])).toFixed(4),
      bottom_right: +(quadStruct[3] / Math.max(1, quadTot[3])).toFixed(4),
    },
  };
}

function renderWithResvg(svgStr, args) {
  const { Resvg } = require('@resvg/resvg-js');
  const fontFiles = findCrispFontFiles();
  const fitTo = args.width
    ? { mode: 'width', value: args.width }
    : { mode: 'zoom', value: args.scale };

  const fontOpts = {
    fontFiles,
    loadSystemFonts: true,
    defaultFontFamily: process.platform === 'win32' ? 'Times New Roman' : 'Liberation Serif',
    serifFamily: process.platform === 'win32' ? 'Times New Roman' : 'Liberation Serif',
    sansSerifFamily: process.platform === 'win32' ? 'Arial' : 'Liberation Sans',
    monospaceFamily: process.platform === 'win32' ? 'Consolas' : 'DejaVu Sans Mono',
  };

  const opts = {
    background: args.bg === 'transparent' ? undefined : args.bg,
    fitTo,
    font: fontOpts,
  };

  const resvg = new Resvg(svgStr, opts);
  const rendered = resvg.render();
  let outW = rendered.width;
  let outH = rendered.height;
  let outPixels = rendered.pixels;
  let pngBuf;
  if (args.crop) {
    const vb = parseSvgViewBox(svgStr);
    const sliced = cropRgbaByViewBox(rendered.pixels, rendered.width, rendered.height, vb, args.crop);
    outW = sliced.width;
    outH = sliced.height;
    outPixels = sliced.rgba;
    pngBuf = encodeRgbaToPng(outPixels, outW, outH);
  } else {
    pngBuf = rendered.asPng();
  }
  fs.mkdirSync(path.dirname(path.resolve(args.output)), { recursive: true });
  fs.writeFileSync(args.output, pngBuf);

  const result = {
    backend: 'resvg',
    input: path.resolve(args.input),
    output: path.resolve(args.output),
    width: outW,
    height: outH,
    bytes: pngBuf.length,
  };
  if (args.crop) {
    result.crop = args.crop;
  }
  if (args.metrics) {
    result.metrics = computePixelMetrics(outPixels, outW, outH);
  }
  if (args.thumb) {
    // True 1x print-scale thumbnail (<= 560px wide) for cold-read legibility audit
    const thumbResvg = new Resvg(svgStr, {
      background: args.bg === 'transparent' ? undefined : args.bg,
      fitTo: { mode: 'zoom', value: 1.0 },
      font: fontOpts,
    });
    const thumbRendered = thumbResvg.render();
    fs.mkdirSync(path.dirname(path.resolve(args.thumb)), { recursive: true });
    fs.writeFileSync(args.thumb, thumbRendered.asPng());
    result.thumb = {
      output: path.resolve(args.thumb),
      width: thumbRendered.width,
      height: thumbRendered.height,
    };
  }
  if (args.pdf) {
    try {
      execFileSync('inkscape', [
        path.resolve(args.input),
        '--export-type=pdf',
        `--export-filename=${path.resolve(args.pdf)}`,
      ], { stdio: 'pipe' });
      result.pdf = path.resolve(args.pdf);
    } catch (_) {
      result.pdf = null;
      result.pdf_note = 'Inkscape CLI not found; skipped vector PDF export.';
    }
  }
  return result;
}

function renderFallback(args) {
  try {
    const dpi = Math.round(96 * args.scale);
    execFileSync('inkscape', [
      path.resolve(args.input),
      '--export-type=png',
      `--export-filename=${path.resolve(args.output)}`,
      `--export-dpi=${dpi}`,
    ], { stdio: 'pipe' });
    return { backend: 'inkscape', input: path.resolve(args.input), output: path.resolve(args.output) };
  } catch (_) {}

  throw new Error(
    'Failed to render SVG: @resvg/resvg-js not installed in scripts/node_modules and Inkscape CLI not found. ' +
    'Run `npm install` inside the skill scripts/ directory.'
  );
}

const args = parseArgs(process.argv);
if (!args.input || !fs.existsSync(args.input)) {
  console.error('Error: input SVG file is required and must exist.');
  process.exit(2);
}

const svgStr = fs.readFileSync(args.input, 'utf8');
let out;
try {
  out = renderWithResvg(svgStr, args);
} catch (err) {
  if (err && err.code === 'MODULE_NOT_FOUND') {
    out = renderFallback(args);
  } else {
    console.error('Render error:', err.message);
    process.exit(1);
  }
}

console.log(JSON.stringify(out, null, 2));
