// Small QR code maker for one job: the join link on the big screen of "Göster Kendini".
// Why our own: no extra library has to be downloaded from another site during a game.
// Fixed form: version 4 (33 x 33 squares), error correction L, mask 0. Fits links up to 78 characters.
const SIZE = 33, DATA = 80, ECC = 20;

// Arithmetic for the error correction (Reed-Solomon over GF(256))
const EXP = [], LOG = [];
for (let i = 0, x = 1; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x > 255) x ^= 0x11d; }
const mul = (a, b) => a && b ? EXP[(LOG[a] + LOG[b]) % 255] : 0;
function eccBytes(data) {
  let gen = [1];
  for (let i = 0; i < ECC; i++) { const n = [...gen, 0]; gen.forEach((g, j) => { n[j + 1] ^= mul(g, EXP[i]); }); gen = n; }
  const rest = [...data, ...Array(ECC).fill(0)];
  for (let i = 0; i < data.length; i++) { const f = rest[i]; if (f) gen.forEach((g, j) => { rest[i + j] ^= mul(g, f); }); }
  return rest.slice(data.length);
}

export function qrMatrix(text) {
  const bytes = [...new TextEncoder().encode(text)];
  if (bytes.length > DATA - 2) throw new Error("QR: link too long");
  // Data: mode "bytes" (0100), length, the text, then fixed filler bytes
  let bits = "0100" + bytes.length.toString(2).padStart(8, "0") + bytes.map(b => b.toString(2).padStart(8, "0")).join("");
  bits += "0".repeat(Math.min(4, DATA * 8 - bits.length));
  bits += "0".repeat((8 - bits.length % 8) % 8);
  const data = bits.match(/.{8}/g).map(b => parseInt(b, 2));
  for (let p = 0; data.length < DATA; p++) data.push(p % 2 ? 0x11 : 0xec);
  const stream = [...data, ...eccBytes(data)].map(b => b.toString(2).padStart(8, "0")).join("");

  const m = Array.from({ length: SIZE }, () => Array(SIZE).fill(null));
  const set = (r, c, v) => { if (r >= 0 && c >= 0 && r < SIZE && c < SIZE) m[r][c] = v ? 1 : 0; };
  // Three big corner squares with a white border, one small square, two dotted lines
  for (const [r0, c0] of [[0, 0], [0, SIZE - 7], [SIZE - 7, 0]])
    for (let r = -1; r < 8; r++) for (let c = -1; c < 8; c++) {
      const d = Math.max(Math.abs(r - 3), Math.abs(c - 3)); set(r0 + r, c0 + c, d < 2 || d === 3);
    }
  for (let r = -2; r < 3; r++) for (let c = -2; c < 3; c++) set(26 + r, 26 + c, Math.max(Math.abs(r), Math.abs(c)) !== 1);
  for (let i = 8; i < SIZE - 8; i++) { set(6, i, i % 2 === 0); set(i, 6, i % 2 === 0); }
  // Form information: error correction L + mask 0, always the same 15 bits
  const form = "111011111000100";
  for (let i = 0; i < 15; i++) {
    const v = form[i] === "1";
    if (i < 6) set(8, i, v); else if (i === 6) set(8, 7, v); else if (i === 7) set(8, 8, v); else if (i === 8) set(7, 8, v); else set(14 - i, 8, v);
    if (i < 7) set(SIZE - 1 - i, 8, v); else set(8, SIZE - 15 + i, v);
  }
  set(SIZE - 8, 8, true);
  // The data runs in a zigzag from the bottom right; mask 0 flips every square where row + column is even
  let k = 0, up = true;
  for (let c = SIZE - 1; c > 0; c -= 2) {
    if (c === 6) c = 5;
    for (let s = 0; s < SIZE; s++) {
      const r = up ? SIZE - 1 - s : s;
      for (const cc of [c, c - 1]) if (m[r][cc] === null) { const b = stream[k++] === "1" ? 1 : 0; m[r][cc] = (r + cc) % 2 ? b : 1 - b; }
    }
    up = !up;
  }
  return m;
}

// Black on white in both colour modes: phone cameras need the contrast and the white border
export function qrSvg(text, label) {
  const m = qrMatrix(text);
  const d = m.map((row, r) => row.map((v, c) => v ? `M${c + 4} ${r + 4}h1v1h-1z` : "").join("")).join("");
  return `<svg viewBox="0 0 ${SIZE + 8} ${SIZE + 8}" role="img" aria-label="${label}" shape-rendering="crispEdges"><rect width="100%" height="100%" fill="#fff"/><path d="${d}" fill="#000"/></svg>`;
}
