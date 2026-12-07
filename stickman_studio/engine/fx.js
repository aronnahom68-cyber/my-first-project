/* STICKMAN STUDIO - effects & overlays: impacts, shockwaves, sparks, impact frames, splashes, embers, speed lines, cards */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const V = SM.V, W = 1920, H = 1080, rgba = (h, a) => SM.rgba(h, a);
function rng(seed) { let a = seed | 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const clamp = SM.clamp;

SM.prepFX = function () {
  for (const e of SM.story.impacts) { if (!e.pos) { const J = SM.evalChar(e.who, e.t, { noScarf: true }); e.pos = e.pos || J[e.j].slice(); if (e.ground) e.pos[1] = 0.02; if (e.color === undefined) e.color = e.who === 'red' ? '#ff9a3b' : '#8fe8ff'; } }
};
function ring3(ctx, center, r, facing, col, w, a) {
  const c = SM.cam, pts = [];
  for (let i = 0; i <= 44; i++) { const an = i / 44 * 6.283;
    pts.push(facing === 'floor' ? [center[0] + Math.cos(an) * r, 0.03, center[2] + Math.sin(an) * r]
      : V.add(center, V.add(V.mul(c.r, Math.cos(an) * r), V.mul(c.u, Math.sin(an) * r)))); }
  SM.strokePoly(ctx, pts.map(SM.proj), col, '#ffffff', Math.max(1.5, w * c.fov / 8), a, 1);
}
SM.drawFX = function (ctx, t) {
  const S = SM.story, c = SM.cam; ctx.globalCompositeOperation = 'lighter';
  // -------- impacts --------
  S.impacts.forEach((e, idx) => {
    const tau = t - e.t; if (tau < 0 || tau > 2.4) return; const p = e.pos, P = e.p;
    if (tau < 0.3) SM.glow(ctx, p, 0.45 * Math.pow(P, 0.5), '#ffffff', 0.5 * Math.pow(1 - tau / 0.3, 2), 1);
    if (tau < 0.5) SM.glow(ctx, p, 0.8 * Math.pow(P, 0.5), e.color, 0.28 * (1 - tau / 0.5), 1);
    if (tau < 0.9) { const r = rng(idx * 977 + 3), n = Math.round(9 * P + 8);
      for (let i = 0; i < n; i++) { let dx = r() - 0.5, dy = r() - 0.15, dz = r() - 0.5; const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l;
        const sp = (4 + r() * 10) * (0.6 + P * 0.12), life = 0.35 + r() * 0.5; if (tau > life) continue;
        const at = tt => [p[0] + dx * sp * tt, Math.max(0.02, p[1] + dy * sp * tt - 4.9 * tt * tt), p[2] + dz * sp * tt];
        SM.strokePoly(ctx, [at(Math.max(0, tau - 0.06)), at(tau)].map(SM.proj), i % 3 ? e.color : '#ffffff', '#ffffff', Math.max(1.2, 0.03 * c.fov / 8), 1 - tau / life, 0); } }
    if (e.ring) { const dur = 0.5 + 0.06 * P; if (tau < dur) { const u = 1 - Math.pow(1 - tau / dur, 3);
      ring3(ctx, p, (0.6 + P * 0.5) * u * 1.4, 'cam', e.color, 0.045 * (1 - tau / dur) + 0.01, 1 - tau / dur);
      if (e.ground) ring3(ctx, p, (1.2 + P * 1.2) * u * 1.6, 'floor', '#ffffff', 0.04, 0.8 * (1 - tau / dur)); } }
    if (e.ground && tau < 1.4) { const r = rng(idx * 41 + 9);
      for (let i = 0; i < 16; i++) { const a = r() * 6.283, sp = 1.2 + r() * (1.5 + P * 0.5), h = 0.2 + r() * 1.0;
        SM.glow(ctx, [p[0] + Math.cos(a) * sp * tau * 1.5, 0.2 + h * Math.sin(Math.min(tau, 1) * 2), p[2] + Math.sin(a) * sp * tau * 1.5], 0.5 + tau * 0.6, '#9fb4ff', 0.13 * (1 - tau / 1.4), 1); } }
    if (e.expl && tau < 1.6) { const u = tau / 1.6; SM.strokePoly(ctx, [[p[0], 0, p[2]], [p[0], 40, p[2]]].map(SM.proj), '#ffffff', '#ffffff', Math.max(4, (1 - u) * 0.9 * c.fov / 10), 0.8 * (1 - u), 1);
      for (let k = 1; k <= 3; k++) if (tau > k * 0.12) ring3(ctx, p, (tau - k * 0.12) * 14, 'floor', '#ffffff', 0.08, 0.8 * (1 - u)); }
  });
  // -------- foot splashes & landings --------
  const flood = SM.story.env.tank;
  for (const s of S.steps) { const tau = t - s.t; if (tau < 0 || tau > 0.5) continue;
    const wet = (t > flood.breakT && Math.hypot(s.pos[0] - flood.x, s.pos[2] - flood.z) < 7) ? 1.8 : 1;
    ring3(ctx, s.pos, (0.06 + tau * 0.7) * wet, 'floor', '#a9bcff', 0.012, 0.5 * (1 - tau / 0.5) * (0.5 + s.p));
    const r = rng(Math.floor(s.t * 100)); for (let i = 0; i < 5 * wet; i++) { const a = r() * 6.283, sp = 0.6 + r() * 1.2, h = tau * (1.8 + r() * 1.5) - 4.9 * tau * tau;
      if (h > 0) SM.strokePoly(ctx, [[s.pos[0] + Math.cos(a) * sp * tau, h, s.pos[2] + Math.sin(a) * sp * tau], [s.pos[0] + Math.cos(a) * sp * (tau - 0.03), Math.max(0, h - 0.05), s.pos[2] + Math.sin(a) * sp * (tau - 0.03)]].map(SM.proj), '#cfe0ff', '#fff', 1.6, 0.7 * (1 - tau / 0.5), 0); } }
  for (const l of S.lands) { const tau = t - l.t; if (tau < 0 || tau > 1.0) continue;
    ring3(ctx, l.pos, (0.3 + tau * 3.2) * (0.6 + l.p * 0.3), 'floor', '#cfd8ff', 0.04 * (1 - tau), 0.7 * (1 - tau));
    for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 + l.t, sp = 1.2 + (i % 3) * 0.6; SM.glow(ctx, [l.pos[0] + Math.cos(a) * sp * tau * 1.4, 0.15 + 0.4 * tau, l.pos[2] + Math.sin(a) * sp * tau * 1.4], 0.45 + tau * 0.5, '#9fb4ff', 0.12 * (1 - tau), 1); } }
  // -------- embers (Ember's rage) --------
  for (const e of (S.embers || [])) { if (t < e.t0 || t > e.t1 + 1.2) continue; const k = SM.smooth((t - e.t0) / 0.5) * (1 - SM.smooth((t - e.t1) / 1.2));
    const J = SM.evalChar(e.who, t, { noScarf: true }), r = rng(31);
    for (let i = 0; i < 46; i++) { const ph = r(), age = ((t * (0.7 + r() * 0.8) + ph) % 1), src = i % 2 ? J.hdL : J.hdR;
      const pp = [src[0] + (r() - 0.5) * 0.4 - age * 0.8, src[1] + age * (1.4 + r() * 1.6), src[2] + (r() - 0.5) * 0.4 + age * 0.3 * Math.sin(i)];
      SM.glow(ctx, pp, 0.09 + 0.05 * r(), age < 0.5 ? '#ffb347' : '#ff4a2a', 0.7 * k * Math.sin(Math.PI * age), 1); } }
  // -------- speed lines --------
  for (const w of (S.speedLines || [])) { const tau = t - w.t; if (tau < 0 || tau > w.dur + 0.1) continue;
    const a = 0.34 * Math.sin(Math.min(1, tau / (w.dur + 0.1)) * Math.PI), r = rng(Math.floor(t * 15) * 31 + 7); ctx.lineCap = 'round';
    for (let i = 0; i < 60; i++) { const ang = r() * 6.283, r0 = H * (0.36 + r() * 0.3), r1 = r0 + H * (0.1 + r() * 0.35);
      ctx.strokeStyle = `rgba(255,255,255,${a * (0.3 + r() * 0.7)})`; ctx.lineWidth = 1 + r() * 3; ctx.beginPath();
      ctx.moveTo(W / 2 + Math.cos(ang) * r0 * 1.5, H / 2 + Math.sin(ang) * r0); ctx.lineTo(W / 2 + Math.cos(ang) * r1 * 1.5, H / 2 + Math.sin(ang) * r1); ctx.stroke(); } }
  // -------- Beacon core --------
  const core = S.env.coreAt(t);
  if (core.vis) { const p = core.pos, spin = t * 1.6;
    SM.glow(ctx, p, 2.4, '#8fe8ff', 0.55 * core.glow, 1); SM.glow(ctx, p, 0.9, '#ffffff', 0.7 * core.glow, 1);
    const s = 0.17, vv = [[s, 0, 0], [-s, 0, 0], [0, s * 1.3, 0], [0, -s * 1.3, 0], [0, 0, s], [0, 0, -s]].map(([x, y, z]) => { const cx = Math.cos(spin), sx = Math.sin(spin); return V.add(p, [x * cx + z * sx, y, -x * sx + z * cx]); });
    for (const [a, b] of [[0, 2], [0, 3], [1, 2], [1, 3], [4, 2], [4, 3], [5, 2], [5, 3], [0, 4], [4, 1], [1, 5], [5, 0]]) SM.strokePoly(ctx, [vv[a], vv[b]].map(SM.proj), '#8fe8ff', '#ffffff', 3, 0.95 * Math.max(0.3, core.glow), 0.5);
    if (core.cracked) for (let k = 0; k < 4; k++) { const a = k * 1.7 + 0.3; SM.strokePoly(ctx, [p, V.add(p, [Math.cos(a) * 0.5, Math.sin(a * 1.3) * 0.5, Math.sin(a) * 0.5])].map(SM.proj), '#ffffff', '#ffffff', 2, 0.9 * (0.5 + 0.5 * Math.sin(t * 60 + k)), 1); } }
  if (core.shards) for (const sh of core.shards) SM.strokePoly(ctx, sh.map(SM.proj), '#8fe8ff', '#ffffff', 3.5, 0.9, 0.6);
};

/* ------------- post / overlays ------------- */
SM.drawOverlays = function (ctx, t, cv) {
  const S = SM.story, st = SM.envState(t);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-over';
  // flashback grade (monochrome sepia + grain)
  const fb = (S.flashbacks || []).find(f => t >= f.t0 && t < f.t1);
  if (fb) { const tmp = SM._tmp || (SM._tmp = document.createElement('canvas')); tmp.width = W; tmp.height = H; tmp.getContext('2d').drawImage(cv, 0, 0);
    ctx.save(); ctx.filter = 'grayscale(1) sepia(0.85) contrast(1.15) brightness(0.95)'; ctx.drawImage(tmp, 0, 0); ctx.restore(); ctx.fillStyle = 'rgba(255,214,150,0.10)'; ctx.fillRect(0, 0, W, H);
    const r = rng(Math.floor(t * 24)); ctx.fillStyle = 'rgba(255,255,255,0.10)'; for (let i = 0; i < 160; i++) ctx.fillRect(r() * W, r() * H, 2, 2); }
  // lightning wash
  if (st.flash > 0.01) { ctx.fillStyle = `rgba(200,215,255,${0.20 * st.flash})`; ctx.fillRect(0, 0, W, H); }
  // impact flashes
  let fl = 0; for (const e of S.impacts) { const tau = t - e.t; if (tau < 0) continue; if (e.expl) fl = Math.max(fl, tau < 0.06 ? 1 : Math.max(0, 1 - (tau - 0.06) / 0.8)); else fl = Math.max(fl, Math.max(0, 1 - tau / 0.12) * 0.05 * e.p); }
  if (fl > 0) { ctx.fillStyle = `rgba(255,255,255,${Math.min(1, fl)})`; ctx.fillRect(0, 0, W, H); }
  // impact frames: 2-frame inverted ink burst
  for (const e of S.impacts) { if (!e.frame) continue; const tau = t - e.t; if (tau < 0 || tau > 2.5 / 30) continue;
    ctx.globalCompositeOperation = 'difference'; ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = 'source-over';
    const q = SM.proj(e.pos) || [W / 2, H / 2], r = rng(idxOf(e)); ctx.strokeStyle = '#000'; ctx.lineCap = 'round';
    for (let i = 0; i < 46; i++) { const a = r() * 6.283, r0 = 60 + r() * 120, r1 = r0 + 300 + r() * 900; ctx.lineWidth = 2 + r() * 9; ctx.beginPath(); ctx.moveTo(q[0] + Math.cos(a) * r0, q[1] + Math.sin(a) * r0); ctx.lineTo(q[0] + Math.cos(a) * r1, q[1] + Math.sin(a) * r1); ctx.stroke(); } }
  // vignette
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.42, W / 2, H / 2, H * 1.05); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.62)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // cards
  for (const cd of (S.cards || [])) { const a = SM.smooth((t - cd.t0) / 0.5) * (1 - SM.smooth((t - cd.t1) / 0.5)); if (a < 0.01) continue; ctx.globalAlpha = a;
    const y = cd.y || H * 0.42; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.shadowColor = cd.glow || '#7a8cff'; ctx.shadowBlur = 28;
    ctx.fillStyle = cd.color || '#ffffff'; ctx.font = `900 ${cd.size || 150}px Impact, "Arial Black", sans-serif`; ctx.letterSpacing = (cd.spacing || 10) + 'px'; ctx.fillText(cd.text, W / 2, y);
    if (cd.sub) { ctx.shadowBlur = 12; ctx.font = `700 ${cd.subSize || 38}px Arial, sans-serif`; ctx.letterSpacing = '12px'; ctx.fillStyle = cd.subColor || '#c9d3ff'; ctx.fillText(cd.sub, W / 2, y + (cd.size || 150) * 0.78); }
    ctx.shadowBlur = 0; ctx.letterSpacing = '0px'; ctx.globalAlpha = 1; }
  // letterbox
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, 118); ctx.fillRect(0, H - 118, W, 118);
  // whiteout cut
  for (const w of (S.whiteCuts || [])) { const tau = (t - w.t) / w.dur; if (tau >= 0 && tau <= 1) { ctx.fillStyle = `rgba(255,255,255,${1 - tau})`; ctx.fillRect(0, 0, W, H); } }
  // subtitles
  for (const sb of (S.subs || [])) { const a = SM.smooth((t - sb.t0) / 0.2) * (1 - SM.smooth((t - sb.t1) / 0.3)); if (a < 0.01) continue; ctx.globalAlpha = a;
    ctx.font = '600 40px Arial, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.shadowColor = '#000'; ctx.shadowBlur = 6;
    ctx.fillStyle = sb.color || '#ffffff'; ctx.fillText(sb.text, W / 2, H - 59); ctx.shadowBlur = 0; ctx.globalAlpha = 1; }
  // fades / dips
  let fo = 0; for (const f of (S.fades || [])) { const tau = (t - f.t) / f.dur; if (tau >= 0 && tau <= 1) fo = Math.max(fo, f.to === 'in' ? 1 - tau : tau); else if (tau > 1 && f.hold && t < f.t + f.dur + f.hold) fo = 1; }
  if (fo > 0) { ctx.fillStyle = `rgba(0,0,0,${fo})`; ctx.fillRect(0, 0, W, H); }
};
const _idx = new Map(); function idxOf(e) { if (!_idx.has(e)) _idx.set(e, _idx.size + 3); return _idx.get(e); }
})();
