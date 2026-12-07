/* STICKMAN STUDIO - character renderer: neon-ink stick figures with hand-drawn line boil, 3D head/eyes/emblem */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const V = SM.V;
const THEME = {
  red:  { col: '#ff3b4e', core: '#ffe1e4', accent: '#ff9a3b' },
  blue: { col: '#3bb4ff', core: '#e0f4ff', accent: '#8fe8ff' },
};
SM.THEME = THEME;
function rgba(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }
SM.rgba = rgba;
const hash = (a, b) => { const x = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return x - Math.floor(x); };

SM.strokePoly = function (ctx, P, col, core, w, alpha, glow) {
  if (P.some(q => !q)) return;
  ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.globalCompositeOperation = 'lighter';
  const path = () => { ctx.beginPath(); ctx.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) ctx.lineTo(P[i][0], P[i][1]); };
  const g = glow === undefined ? 1 : glow;
  if (g > 0) { ctx.strokeStyle = rgba(col, 0.09 * alpha * g); ctx.lineWidth = w * 4.4; path(); ctx.stroke();
    ctx.strokeStyle = rgba(col, 0.22 * alpha * g); ctx.lineWidth = w * 2.3; path(); ctx.stroke(); }
  ctx.strokeStyle = rgba(col, 0.92 * alpha); ctx.lineWidth = w; path(); ctx.stroke();
  ctx.strokeStyle = rgba(core, 0.8 * alpha); ctx.lineWidth = Math.max(1, w * 0.36); path(); ctx.stroke();
};

/* opts: alpha, refl (mirror in the floor), ghost (no face details), t */
SM.drawChar = function (ctx, J, opts) {
  opts = opts || {};
  const th = THEME[J.who], alpha = opts.alpha === undefined ? 1 : opts.alpha, refl = !!opts.refl;
  const fr = Math.floor((opts.t || 0) * 12);                 // line boil on "twos" (12 fps)
  const cam = SM.cam;
  let jid = 0;
  const pr = (p, boil) => {
    const q = SM.proj(refl ? [p[0], -p[1], p[2]] : p); jid++; if (!q) return null;
    const a = boil === false ? 0 : 1.5;
    return [q[0] + (hash(jid, fr) - 0.5) * a, q[1] + (hash(jid + 91, fr) - 0.5) * a, q[2]];
  };
  const S = {}; const names = ['pel', 'mid', 'chest', 'neck', 'headC', 'shL', 'shR', 'hpL', 'hpR', 'elL', 'hdL', 'elR', 'hdR', 'knL', 'anL', 'knR', 'anR', 'toeL', 'toeR'];
  for (const n of names) S[n] = pr(J[n]);
  const wpx = (wm, q) => (q ? Math.max(1.4, wm * cam.fov / q[2]) : 2);
  const seg = (a, b, wm) => { if (!a || !b) return; SM.strokePoly(ctx, [a, b], th.col, th.core, wpx(wm, a), alpha, 1); };
  // legs, pelvis, spine, shoulders, arms (back-to-front by depth so limbs overlap believably)
  const limbs = [
    [S.hpL, S.knL, 0.092, J.knL], [S.knL, S.anL, 0.078, J.anL], [S.anL, S.toeL, 0.06, J.toeL],
    [S.hpR, S.knR, 0.092, J.knR], [S.knR, S.anR, 0.078, J.anR], [S.anR, S.toeR, 0.06, J.toeR],
    [S.shL, S.elL, 0.076, J.elL], [S.elL, S.hdL, 0.066, J.hdL],
    [S.shR, S.elR, 0.076, J.elR], [S.elR, S.hdR, 0.066, J.hdR],
  ];
  const dcam = p => V.len(V.sub(p, cam.cp));
  limbs.sort((a, b) => dcam(b[3]) - dcam(a[3]));
  seg(S.hpL, S.hpR, 0.08);
  for (const l of limbs.slice(0, 5)) seg(l[0], l[1], l[2]);
  if (S.pel && S.mid && S.chest) SM.strokePoly(ctx, [S.pel, S.mid, S.chest], th.col, th.core, wpx(0.105, S.mid), alpha, 1);
  seg(S.shL, S.shR, 0.085); seg(S.chest, S.neck, 0.07);
  for (const l of limbs.slice(5)) seg(l[0], l[1], l[2]);
  // fists
  for (const k of ['hdL', 'hdR']) { const q = S[k]; if (!q) continue; const r = Math.max(2, 0.062 * cam.fov / q[2]);
    ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = rgba(th.core, 0.9 * alpha); ctx.beginPath(); ctx.arc(q[0], q[1], r, 0, 7); ctx.fill();
    ctx.strokeStyle = rgba(th.col, 0.7 * alpha); ctx.lineWidth = r * 0.5; ctx.stroke(); }
  // head (circle + 3D headband ring + eyes)
  const hq = S.headC;
  if (hq) {
    const r = J.hr * cam.fov / hq[2], w = wpx(0.085, hq);
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = rgba(th.col, 0.09 * alpha); ctx.lineWidth = w * 4.4; ctx.beginPath(); ctx.arc(hq[0], hq[1], r, 0, 7); ctx.stroke();
    ctx.strokeStyle = rgba(th.col, 0.22 * alpha); ctx.lineWidth = w * 2.3; ctx.stroke();
    ctx.strokeStyle = rgba(th.col, 0.92 * alpha); ctx.lineWidth = w; ctx.stroke();
    ctx.strokeStyle = rgba(th.core, 0.8 * alpha); ctx.lineWidth = Math.max(1, w * 0.36); ctx.stroke();
    // headband ring (horizontal ring around the head => reads as 3D, front vs back)
    const up = V.norm(V.sub(J.headC, J.neck)), side = J.Sc, fwd = J.Fh; const ring = [];
    for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI * 2, rr = J.hr * 0.97;
      ring.push(pr(V.add(V.add(V.madd(J.headC, up, 0.07), V.mul(fwd, Math.cos(a) * rr * 0.96)), V.mul(side, Math.sin(a) * rr * 0.96)), false)); }
    SM.strokePoly(ctx, ring, th.accent, '#ffffff', Math.max(1.4, 0.03 * cam.fov / hq[2]), alpha * 0.95, 0.6);
    if (!opts.ghost) {
      const toCam = V.norm(V.sub(cam.cp, J.headC)), face = V.dot(J.Fh, toCam);
      if (face > 0.05) { const a = Math.min(1, face * 2.2) * alpha;
        for (const sgn of [-1, 1]) { const e = V.add(V.madd(V.madd(J.headC, J.Fh, J.hr * 0.93), up, 0.035), V.mul(side, sgn * 0.065)); const q = pr(e, false);
          if (q && V.dot(V.norm(V.sub(e, J.headC)), toCam) > 0.12) { ctx.strokeStyle = `rgba(255,255,255,${a})`; ctx.lineWidth = Math.max(1.5, 0.022 * cam.fov / q[2]); ctx.lineCap = 'round';
            ctx.beginPath(); ctx.moveTo(q[0], q[1] - 0.028 * cam.fov / q[2]); ctx.lineTo(q[0], q[1] + 0.012 * cam.fov / q[2]); ctx.stroke(); } } }
      // chest emblem (only on the front)
      const tc = V.norm(V.sub(cam.cp, J.chest)), cf = V.dot(J.Fc, tc);
      if (cf > 0.1) { const o = V.madd(V.madd(J.chest, J.Uc, -0.16), J.Fc, 0.055), pts = J.who === 'red'
          ? [[0, 0.08], [0.06, -0.05], [0, -0.01], [-0.06, -0.05], [0, 0.08]] : [[0.03, 0.08], [-0.03, 0.01], [0.03, 0.01], [-0.03, -0.07]];
        const P2 = pts.map(([x, y]) => pr(V.add(V.madd(o, J.Uc, y), V.mul(J.Sc, x)), false));
        SM.strokePoly(ctx, P2, th.accent, '#fff', Math.max(1.2, 0.022 * cam.fov / ((S.chest || [0, 0, 6])[2])), alpha * Math.min(1, cf * 2), 0.4); }
    }
  }
  // scarf (verlet-simulated)
  if (J.scarf && !opts.ghost) {
    const sp = J.scarf.map(p => pr(p, false));
    for (let i = 0; i < sp.length - 1; i++) { const wd = 0.065 * (1 - i / sp.length * 0.75);
      if (sp[i] && sp[i + 1]) SM.strokePoly(ctx, [sp[i], sp[i + 1]], th.accent, '#ffffff', Math.max(1.2, wd * cam.fov / sp[i][2]), alpha * (1 - i / sp.length * 0.4), 0.7); }
  }
};
})();
