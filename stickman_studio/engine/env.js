/* STICKMAN STUDIO - environment: rain-soaked rooftop over a dying city, Beacon tower, destructible water tank, lightning */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const V = SM.V, W = 1920, H = 1080;
const rgba = (h, a) => SM.rgba(h, a);
function rng(seed) { let a = seed | 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const mixc = (a, b, u) => { const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
  const c = (s) => Math.round(((pa >> s) & 255) * (1 - u) + ((pb >> s) & 255) * u);
  return `rgb(${c(16)},${c(8)},${c(0)})`; };

/* clip a world polygon against the near plane, then project */
function projPoly(pts) {
  const c = SM.cam, near = 0.3, out = [];
  const vs = pts.map(p => { const v = [p[0] - c.cp[0], p[1] - c.cp[1], p[2] - c.cp[2]]; return { v, z: V.dot(v, c.f) }; });
  for (let i = 0; i < vs.length; i++) {
    const a = vs[i], b = vs[(i + 1) % vs.length];
    if (a.z >= near) out.push(a.v);
    if ((a.z >= near) !== (b.z >= near)) { const u = (near - a.z) / (b.z - a.z); out.push(V.lerp(a.v, b.v, u)); }
  }
  if (out.length < 3) return null;
  return out.map(v => { const z = V.dot(v, c.f); return [W / 2 + c.fov * V.dot(v, c.r) / z, H / 2 - c.fov * V.dot(v, c.u) / z, z]; });
}
SM.projPoly = projPoly;
function fillPoly(ctx, pts, fill, stroke, lw) {
  const P = projPoly(pts); if (!P) return null;
  ctx.beginPath(); ctx.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) ctx.lineTo(P[i][0], P[i][1]); ctx.closePath();
  if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw || 1; ctx.stroke(); }
  return P;
}
SM.fillPoly = fillPoly;
function box(ctx, cx, cy, cz, hx, hy, hz, fillFn, edge, opts) {
  const c = SM.cam, faces = [
    { n: [1, 0, 0], p: [[1, -1, -1], [1, -1, 1], [1, 1, 1], [1, 1, -1]] }, { n: [-1, 0, 0], p: [[-1, -1, 1], [-1, -1, -1], [-1, 1, -1], [-1, 1, 1]] },
    { n: [0, 1, 0], p: [[-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]] },
    { n: [0, 0, 1], p: [[1, -1, 1], [-1, -1, 1], [-1, 1, 1], [1, 1, 1]] }, { n: [0, 0, -1], p: [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1]] }];
  const res = [];
  for (const f of faces) {
    const fc = [cx + f.n[0] * hx, cy + f.n[1] * hy, cz + f.n[2] * hz];
    if (V.dot(f.n, V.sub(c.cp, fc)) <= 0) continue;
    const pts = f.p.map(q => [cx + q[0] * hx, cy + q[1] * hy, cz + q[2] * hz]);
    const P = fillPoly(ctx, pts, fillFn(f.n, fc), edge, opts && opts.lw);
    res.push({ f, P, pts });
  }
  return res;
}

/* ---------- static scene data ---------- */
let CITY = null;
function buildCity() {
  const r = rng(11), L = [];
  for (let i = 0; i < 84; i++) {
    const ang = r() * Math.PI * 2, rad = 24 + Math.pow(r(), 0.7) * 110;
    const x = Math.cos(ang) * rad, z = Math.sin(ang) * rad - 4, w = 5 + r() * 11, d = 5 + r() * 11, top = -10 + r() * (rad > 70 ? 75 : 34);
    const b = { x, z, w, d, top, bot: -90, win: [] };
    const cols = Math.max(2, Math.floor(w / 2.6)), rows = Math.min(14, Math.floor((top + 40) / 3.4));
    for (let k = 0; k < 4; k++) for (let cI = 0; cI < cols; cI++) for (let rI = 0; rI < rows; rI++) {
      if (r() < 0.45) b.win.push({ face: k, c: cI, r: rI, col: r() < 0.7 ? '#ffd88a' : (r() < 0.5 ? '#8fe8ff' : '#ff8fd0'), die: r() * 0.7, flick: r() });
    }
    b.cols = cols; b.dist = Math.hypot(x, z);
    L.push(b);
  }
  L.sort((a, b) => b.dist - a.dist); return L;
}
const STARS = (() => { const r = rng(5), a = []; for (let i = 0; i < 90; i++) a.push([r() * 6.28, 0.12 + r() * 0.5, r()]); return a; })();
const RAIN = (() => { const r = rng(21), a = []; for (let i = 0; i < 900; i++) a.push([r(), r(), r(), 0.7 + r() * 0.6]); return a; })();
const BOLT = (() => { const r = rng(77), pts = [[0.5, 0]]; let x = 0.5; for (let i = 1; i <= 14; i++) { x += (r() - 0.5) * 0.12; pts.push([x, i / 14 * 0.55]); } return pts; })();

SM.envState = function (t) {          // time-varying scene values used by env + fx
  const E = SM.story.env;
  const k = (arr, tt) => { const n = arr.length; if (tt <= arr[0][0]) return arr[0][1]; if (tt >= arr[n - 1][0]) return arr[n - 1][1];
    let i = 0; while (!(tt >= arr[i][0] && tt < arr[i + 1][0])) i++; const u = SM.smooth((tt - arr[i][0]) / (arr[i + 1][0] - arr[i][0])); return arr[i][1] + (arr[i + 1][1] - arr[i][1]) * u; };
  let flash = 0; for (const lt of E.lightning) { const tau = t - lt; if (tau >= 0 && tau < 0.9) flash = Math.max(flash, (tau < 0.08 ? 1 : 0.15 + 0.85 * Math.exp(-(tau - 0.08) * 12)) * (tau > 0.12 && tau < 0.2 ? 0.35 : 1)); }
  return { beacon: k(E.beacon, t), rain: k(E.rain, t), flash, tankBreak: E.tank.breakT, t };
};

SM.drawEnv = function (ctx, t) {
  if (!CITY) CITY = buildCity();
  const E = SM.story.env, st = SM.envState(t), c = SM.cam, tgt = c.tgt;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.translate(W / 2, H / 2); ctx.rotate(c.roll); ctx.translate(-W / 2, -H / 2);
  ctx.globalCompositeOperation = 'source-over';
  // sky
  const dark = 1 - st.flash * 0.45, g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, mixc('#03040d', '#2a3358', st.flash * 0.9)); g.addColorStop(0.5, mixc('#0b0f26', '#3b4678', st.flash * 0.8)); g.addColorStop(1, mixc('#171a3a', '#4a5590', st.flash * 0.7));
  ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);
  // horizon haze glow (city light, fades at blackout)
  const lights = k01(E.cityLight, t);
  const hzp = V.add(c.cp, V.mul([c.f[0], 0, c.f[2]], 80)); const hp = SM.proj([hzp[0], 0, hzp[2]]);
  if (hp) { const gg = ctx.createRadialGradient(hp[0], hp[1], 0, hp[0], hp[1], 1100); gg.addColorStop(0, rgba('#5a3cff', 0.28 * lights)); gg.addColorStop(0.4, rgba('#ff4fa0', 0.09 * lights)); gg.addColorStop(1, rgba('#5a3cff', 0));
    ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = gg; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over'; }
  // distant lightning bolt
  for (const lt of E.lightning) { const tau = t - lt; if (tau > 0 && tau < 0.18 && E.bolts) { const a = (0.18 - tau) / 0.18; const ang = (lt * 7.3) % 6.28;
    const base = V.add(c.cp, [Math.cos(ang) * 120, 0, Math.sin(ang) * 120 - 4]); const pts = BOLT.map(([x, y]) => [base[0] + (x - 0.5) * 60, 90 - y * 160, base[2]]);
    SM.strokePoly(ctx, pts.map(SM.proj), '#cfd8ff', '#ffffff', 5, a, 1); } }
  // skyline
  const fogC = '#141a3d';
  for (const b of CITY) {
    const dist = Math.hypot(b.x - c.cp[0], b.z - c.cp[2]), fog = 1 - Math.exp(-dist / 95);
    const sideCol = (n) => mixc(n[0] || n[2] ? (Math.abs(n[0]) > 0 ? '#0e1330' : '#0a0e28') : '#10163a', fogC, fog * 0.85);
    const faces = box(ctx, b.x, (b.top + b.bot) / 2, b.z, b.w / 2, (b.top - b.bot) / 2, b.d / 2, (n) => n[1] ? mixc('#1a2150', fogC, fog) : sideCol(n), null);
    // windows
    const live = (w) => { const T0 = E.blackout.t0 + b.dist / E.blackout.speed + w.die; if (t < T0 - 0.25) return 1; if (t > T0) return 0; return (Math.sin(t * 40 + w.flick * 9) > 0.1) ? 0.8 : 0.1; };
    for (const fc of faces) {
      const nrm = fc.f.n; if (nrm[1]) continue;
      const k = nrm[0] > 0 ? 0 : nrm[0] < 0 ? 1 : nrm[2] > 0 ? 2 : 3;
      const hxx = b.w / 2, hzz = b.d / 2, wd = (k < 2 ? b.d : b.w), cols = b.cols;
      for (const w of b.win) {
        if (w.face !== k) continue; const a = live(w) * lights; if (a <= 0.02) continue;
        const u = (w.c + 0.5) / cols - 0.5, y = b.top - 2 - w.r * 3.4;
        const ctr = k < 2 ? [b.x + nrm[0] * hxx, y, b.z + u * wd] : [b.x + u * wd, y, b.z + nrm[2] * hzz];
        const q = SM.proj(ctr); if (!q) continue; const s = Math.max(1.1, 1.2 * c.fov / q[2]);
        ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(w.col, 0.75 * a * (1 - fog * 0.5)); ctx.fillRect(q[0] - s * 0.5, q[1] - s * 0.7, s, s * 1.4);
      }
    }
    ctx.globalCompositeOperation = 'source-over';
  }
  // ground haze band
  if (hp) { const hg = ctx.createLinearGradient(0, hp[1] - 180, 0, hp[1] + 120); hg.addColorStop(0, 'rgba(20,26,61,0)'); hg.addColorStop(0.55, rgba('#1a2150', 0.55)); hg.addColorStop(1, 'rgba(20,26,61,0)'); ctx.fillStyle = hg; ctx.fillRect(0, hp[1] - 180, W, 300); }

  // ---------- rooftop ----------
  const R = E.roof, hx = R.hx, hz = R.hz;
  fillPoly(ctx, [[-hx, 0, -hz], [hx, 0, -hz], [hx, 0, hz], [-hx, 0, hz]], mixc('#0b0f26', '#2b3563', st.flash * 0.6), null);
  // slab seams
  ctx.globalCompositeOperation = 'lighter';
  for (let x = -hx; x <= hx + 0.01; x += 2.5) SM.strokePoly(ctx, [[x, 0.005, -hz], [x, 0.005, hz]].map(SM.proj), '#4c5aa8', '#6a78c8', 1.3, 0.22, 0);
  for (let z = -hz; z <= hz + 0.01; z += 2.333) SM.strokePoly(ctx, [[-hx, 0.005, z], [hx, 0.005, z]].map(SM.proj), '#4c5aa8', '#6a78c8', 1.3, 0.22, 0);
  // puddles (sheen)
  for (const [px, pz, pr] of [[-3, 1.2, 1.6], [2.5, -1.5, 1.2], [-6, -1.5, 1.4], [5, 3, 1.8], [0.5, 3.4, 1.1]]) {
    const ring = []; for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283; ring.push([px + Math.cos(a) * pr, 0.01, pz + Math.sin(a) * pr * 0.7]); }
    fillPoly(ctx, ring, rgba('#7a8cff', 0.10 + st.flash * 0.15), null); }
  // flood (after the tank bursts)
  const tb = E.tank, tau = t - tb.breakT;
  if (tau > 0) { const rr = 1.0 + 6.5 * (1 - Math.exp(-tau * 0.9)), ring = [];
    for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283; ring.push([tb.x + Math.cos(a) * rr * 1.25, 0.012, tb.z + Math.sin(a) * rr]); }
    fillPoly(ctx, ring, rgba('#6fa8ff', 0.20), null);
    for (let k = 0; k < 3; k++) { const q = ((tau * 0.6 + k / 3) % 1), r2 = q * rr * 1.2; const rg = []; for (let i = 0; i <= 28; i++) { const a = i / 28 * 6.283; rg.push([tb.x + Math.cos(a) * r2 * 1.25, 0.02, tb.z + Math.sin(a) * r2]); }
      SM.strokePoly(ctx, rg.map(SM.proj), '#9fc4ff', '#ffffff', 2, 0.35 * (1 - q), 0); } }
  // parapet with neon strip
  const pw = 0.3, ph = 0.65;
  const wall = (x0, z0, x1, z1) => { const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, sx = Math.abs(x1 - x0) / 2 + pw / 2, sz = Math.abs(z1 - z0) / 2 + pw / 2;
    box(ctx, cx, ph / 2, cz, sx, ph / 2, sz, (n) => n[1] ? '#1b2250' : '#0f1431', rgba('#5b6cff', 0.35), { lw: 1.2 });
    const a = [x0, 0.04, z0], b = [x1, 0.04, z1]; SM.strokePoly(ctx, [a, b].map(SM.proj), '#3bb4ff', '#bfe9ff', 3, 0.55, 0.6); };
  wall(-hx, -hz, hx, -hz); wall(-hx, hz, hx, hz); wall(-hx, -hz, -hx, hz); wall(hx, -hz, hx, hz);
  // props: vents, AC unit
  box(ctx, -7, 0.7, -4.6, 0.9, 0.7, 0.6, (n) => n[1] ? '#222a5c' : '#10163a', rgba('#6a78ff', 0.4));
  box(ctx, -8.2, 0.55, 3.2, 0.8, 0.55, 1.0, (n) => n[1] ? '#222a5c' : '#10163a', rgba('#6a78ff', 0.4));
  box(ctx, 8.2, 0.6, 3.6, 0.7, 0.6, 0.7, (n) => n[1] ? '#222a5c' : '#10163a', rgba('#6a78ff', 0.4));

  // ---------- Beacon tower ----------
  const T = E.tower, bi = st.beacon, tx = T.x, tz = T.z, top = 12.5;
  box(ctx, tx, 0.3, tz, 1.8, 0.3, 1.8, (n) => n[1] ? '#1d2552' : '#10163a', rgba('#5b6cff', 0.5));
  const legs = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => ({ b: [tx + a * 1.3, 0.6, tz + b * 1.3], t: [tx + a * 0.28, top, tz + b * 0.28] }));
  const col = mixc('#3a4690', '#8fd8ff', bi), ca = 0.5 + 0.4 * bi;
  for (const l of legs) SM.strokePoly(ctx, [l.b, l.t].map(SM.proj), col, '#dfe8ff', 4, ca, 0.8);
  for (let h = 1; h <= 7; h++) { const u = h / 8, ring = legs.map(l => V.lerp(l.b, l.t, u)); ring.push(ring[0]);
    SM.strokePoly(ctx, ring.map(SM.proj), col, '#dfe8ff', 2.2, ca * 0.8, 0.5);
    if (h < 7) for (let i = 0; i < 4; i++) { const a = V.lerp(legs[i].b, legs[i].t, u), b2 = V.lerp(legs[(i + 1) % 4].b, legs[(i + 1) % 4].t, u + 1 / 8); SM.strokePoly(ctx, [a, b2].map(SM.proj), col, '#dfe8ff', 1.4, ca * 0.5, 0); } }
  SM.strokePoly(ctx, [[tx, top, tz], [tx, top + 3, tz]].map(SM.proj), '#9aa8ff', '#fff', 3, 0.8, 0.5);
  const blink = (Math.sin(t * 3.1) > 0.4 ? 1 : 0.15) * (E.beaconAlive(t) ? 1 : (t < E.blackout.t0 + 1.5 ? 0.6 : 0)); const bq = SM.proj([tx, top + 3.1, tz]);
  if (bq) { ctx.globalCompositeOperation = 'lighter'; const gr = ctx.createRadialGradient(bq[0], bq[1], 0, bq[0], bq[1], 60); gr.addColorStop(0, rgba('#ff3b4e', 0.9 * blink)); gr.addColorStop(1, rgba('#ff3b4e', 0)); ctx.fillStyle = gr; ctx.fillRect(bq[0] - 60, bq[1] - 60, 120, 120); }
  // beacon core socket + light column
  const cs = [tx, 1.55, tz]; glow(ctx, cs, 2.6, '#8fe8ff', 0.32 * bi, 1.0);
  if (bi > 0.02) { SM.strokePoly(ctx, [[tx, 1.7, tz], [tx, 40, tz]].map(SM.proj), '#8fe8ff', '#ffffff', 0.9 * c.fov / 12 * 0.1 + 6, 0.10 + 0.22 * bi, 1); }
  // water tank
  drawTank(ctx, t, tb);
};
function k01(arr, tt) { const n = arr.length; if (tt <= arr[0][0]) return arr[0][1]; if (tt >= arr[n - 1][0]) return arr[n - 1][1];
  let i = 0; while (!(tt >= arr[i][0] && tt < arr[i + 1][0])) i++; return arr[i][1] + (arr[i + 1][1] - arr[i][1]) * SM.smooth((tt - arr[i][0]) / (arr[i + 1][0] - arr[i][0])); }
function glow(ctx, p, rad, col, a, scale) { const q = SM.proj(p); if (!q || a < 0.01) return; const R = rad * SM.cam.fov / q[2] * (scale || 1);
  const g = ctx.createRadialGradient(q[0], q[1], 0, q[0], q[1], R); g.addColorStop(0, rgba(col, a)); g.addColorStop(0.4, rgba(col, a * 0.3)); g.addColorStop(1, rgba(col, 0));
  ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(q[0] - R, q[1] - R, R * 2, R * 2); ctx.globalCompositeOperation = 'source-over'; }
SM.glow = glow;

/* ---------- water tank: intact -> staves fly + water bursts ---------- */
function drawTank(ctx, t, tb) {
  const N = 14, r = 1.05, y0 = 1.4, y1 = 3.4, tau = t - tb.breakT;
  // legs
  if (tau < 0.0) for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) SM.strokePoly(ctx, [[tb.x + a * 0.8, 0, tb.z + b * 0.8], [tb.x + a * 0.8, y0, tb.z + b * 0.8]].map(SM.proj), '#5b6cff', '#bfc8ff', 5, 0.7, 0.4);
  const rs = (i) => { let a = Math.sin(i * 12.9898) * 43758.5453; return a - Math.floor(a); };
  const staves = [];
  for (let i = 0; i < N; i++) {
    const a0 = i / N * 6.283, a1 = (i + 1) / N * 6.283;
    if (tau < 0) {
      const pts = [[tb.x + Math.cos(a0) * r, y0, tb.z + Math.sin(a0) * r], [tb.x + Math.cos(a1) * r, y0, tb.z + Math.sin(a1) * r], [tb.x + Math.cos(a1) * r, y1, tb.z + Math.sin(a1) * r], [tb.x + Math.cos(a0) * r, y1, tb.z + Math.sin(a0) * r]];
      const nrm = [Math.cos((a0 + a1) / 2), 0, Math.sin((a0 + a1) / 2)], mc = V.lerp(pts[0], pts[2], 0.5);
      if (V.dot(nrm, V.sub(SM.cam.cp, mc)) > 0) { const sh = 0.5 + 0.5 * V.dot(nrm, V.norm([0.3, 0.2, 1]));
        fillPoly(ctx, pts, mixc('#161c44', '#2b3770', sh), rgba('#8fa0ff', 0.45), 1.2); }
    } else {
      const am = (a0 + a1) / 2, c0 = [tb.x + Math.cos(am) * r, (y0 + y1) / 2, tb.z + Math.sin(am) * r];
      const vel = [Math.cos(am) * (2 + rs(i) * 3) + 2.5, 1.5 + rs(i + 9) * 3.5, Math.sin(am) * (1.5 + rs(i + 3) * 2.5)];
      const T = Math.min(tau, 1.6); let p = [c0[0] + vel[0] * T, Math.max(0.06, c0[1] + vel[1] * T - 4.9 * T * T), c0[2] + vel[2] * T];
      const spin = (rs(i + 5) - 0.5) * 9 * Math.min(tau, 0.9), d = [Math.sin(spin), Math.cos(spin) * (p[1] > 0.1 ? 1 : 0.1), Math.sin(spin * 0.7) * 0.4];
      staves.push([V.madd(p, d, -0.9), V.madd(p, d, 0.9)]);
    }
  }
  if (tau >= 0) for (const s of staves) SM.strokePoly(ctx, s.map(SM.proj), '#5b6cff', '#bfc8ff', 5, 0.9, 0.5);
  if (tau < 0) { // tank top rim
    const rim = []; for (let i = 0; i <= 28; i++) { const a = i / 28 * 6.283; rim.push([tb.x + Math.cos(a) * r, y1, tb.z + Math.sin(a) * r]); }
    SM.strokePoly(ctx, rim.map(SM.proj), '#8fa0ff', '#fff', 2.5, 0.6, 0.5); }
  // water burst droplets
  if (tau >= 0 && tau < 2.6) { const ctxL = ctx; ctxL.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 260; i++) { const a = rs(i * 1.7) * 6.283, sp = 1.5 + rs(i * 3.1) * 7.5, up = 2 + rs(i * 5.3) * 7;
      const life = 1 + rs(i * 7.7) * 1.4; if (tau > life) continue;
      const pf = (tt) => [tb.x + Math.cos(a) * sp * tt * 0.8 + 1.0 * tt, Math.max(0.03, 2.2 + up * tt - 4.9 * tt * tt), tb.z + Math.sin(a) * sp * tt * 0.8];
      SM.strokePoly(ctx, [pf(Math.max(0, tau - 0.05)), pf(tau)].map(SM.proj), '#9fc4ff', '#ffffff', 2.2, 0.8 * (1 - tau / life), 0); } }
}

/* ---------- rain (screen-space-aware, world-volume streaks) + lightning wash ---------- */
SM.drawRain = function (ctx, t) {
  const st = SM.envState(t); if (st.rain < 0.02) return;
  const c = SM.cam, ctr = c.tgt, ex = [22, 16, 22]; ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  const wind = [-1.1, 0, 0.4];
  for (const [a, b, d, sp] of RAIN) {
    const x = ctr[0] + (a - 0.5) * ex[0] * 2, z = ctr[2] + (d - 0.5) * ex[2] * 2;
    const y = ((b * ex[1] * 2 - t * 13 * sp) % (ex[1] * 2) + ex[1] * 2) % (ex[1] * 2) - 1.5;
    const p0 = [x, y, z], p1 = [x + wind[0] * 0.12, y + 0.7 * sp, z + wind[2] * 0.12];
    const q0 = SM.proj(p0), q1 = SM.proj(p1); if (!q0 || !q1) continue;
    ctx.strokeStyle = rgba('#a9bcff', (0.16 + 0.12 * st.flash) * st.rain * Math.min(1, 14 / q0[2] + 0.2)); ctx.lineWidth = Math.max(0.8, 0.012 * c.fov / q0[2]);
    ctx.beginPath(); ctx.moveTo(q0[0], q0[1]); ctx.lineTo(q1[0], q1[1]); ctx.stroke();
  }
  // floor splashes
  const hx = SM.story.env.roof.hx, hz = SM.story.env.roof.hz;
  for (let i = 0; i < 90; i++) { const a = (Math.sin(i * 7.7) * 43758.5453) % 1, b = (Math.sin(i * 3.3) * 12345.678) % 1, ph = ((t * (1.3 + (i % 5) * 0.2) + i * 0.37) % 1);
    const px = (Math.abs(a) * 2 - 1) * hx, pz = (Math.abs(b) * 2 - 1) * hz, rr = 0.05 + ph * 0.22; const ring = []; for (let k = 0; k <= 10; k++) { const an = k / 10 * 6.283; ring.push([px + Math.cos(an) * rr, 0.012, pz + Math.sin(an) * rr * 0.7]); }
    SM.strokePoly(ctx, ring.map(SM.proj), '#a9bcff', '#ffffff', 1.1, 0.3 * (1 - ph) * st.rain, 0); }
};
})();
