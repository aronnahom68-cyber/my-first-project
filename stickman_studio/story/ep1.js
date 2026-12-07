/* HOLLOWLIGHT  -  Stick League: Episode 1
   LORE: The city of Lumen runs on a single Beacon Core. Volt (blue) is its last Keeper. Two years ago Ember (red) was his
   sparring partner and his best friend, until the Core's price came due: every night it burns a district of the city's
   dreams to keep the lights on. Ember wants it shut off - Volt believes without it the city dies. Tonight she climbs the
   Beacon rooftop to take it. Neither is the villain. The Core is not built for two people who both love Lumen.
   Time is in seconds; the authored beats are listed in order below. */
var SM = globalThis.SM = globalThis.SM || {};
SM.buildStory = function () {
'use strict';
const M = SM.M, T = SM.T, V = SM.V, PI = Math.PI;
const S = { duration: 57, tracks: { red: { keys: [], path: [] }, blue: { keys: [], path: [] } },
  impacts: [], shots: [], cards: [], subs: [], flashbacks: [], embers: [], speedLines: [], whiteCuts: [], fades: [], log: [] };
SM.story = S; SM.attachments = [];

/* ---------------- ENVIRONMENT / TIMING CONSTANTS ---------------- */
const TOWER = { x: -6.6, z: -3.7 }, TANK = { x: 5.4, z: -3.3 };
const T_TANK = 29.05;           // water tank bursts
const T_PULL = 40.1;            // Ember tears the Core out of its socket
const T_LAND = 42.25;           // Core lands on the roof
const T_SHATTER = 43.95;        // Core shatters between the fists -> blackout
const SOCKET = [TOWER.x, 1.55, TOWER.z];

/* ---------------- authoring helpers ---------------- */
function put(t, cx, cz, ax, D, ease) {        // place the pair around centre (cx,cz) with axis angle ax (red -> blue)
  const ux = Math.cos(ax), uz = Math.sin(ax);
  T.path('red', t, cx - ux * D / 2, cz - uz * D / 2, ease); T.path('blue', t, cx + ux * D / 2, cz + uz * D / 2, ease);
}
function snap(o) {      // refine the striking limb's contact-key target so the fist/foot lands exactly on the defender's joint
  const t = o.t, ch = o.aj[0] === 'h' ? 'h' + o.aj[2] : 'f' + o.aj[2], keys = S.tracks[o.atk].keys;
  const ck = keys.find(k => Math.abs(k.t - t) < 1e-6); if (!ck) return;
  const A = SM.evalChar(o.atk, t, { noScarf: true, noAttach: true }), B = SM.evalChar(o.def, t, { noScarf: true, noAttach: true });
  const a = A[o.aj], b = B[o.dj], d = V.sub(a, b), L = V.len(d) || 1, want = o.gap === undefined ? 0.2 : o.gap;
  if (L < want + 0.02) return;
  const dl = V.mul(d, (want - L) / L);                          // world delta moving the hand toward the target
  let loc; if (ch[0] === 'h') loc = [V.dot(dl, A.Fc), V.dot(dl, A.Uc), V.dot(dl, A.Sc)];
  else { const F = [Math.cos(A.psi), 0, Math.sin(A.psi)], Sd = [-Math.sin(A.psi), 0, Math.cos(A.psi)]; loc = [V.dot(dl, F), dl[1], V.dot(dl, Sd)]; }
  const m = Math.hypot(loc[0], loc[1], loc[2]); if (m > 0.45) { const k = 0.45 / m; loc = loc.map(x => x * k); }
  const base = ck.pose[ch].slice();
  for (const k of keys) if (Math.abs(k.t - t) < 0.1 && k.pose[ch].every((x, i) => Math.abs(x - base[i]) < 1e-6)) k.pose[ch] = [base[0] + loc[0], base[1] + loc[1], base[2] + loc[2]];
  const A2 = SM.evalChar(o.atk, t, { noScarf: true, noAttach: true }); S.log.push('  snap ' + o.aj + ' gap ' + L.toFixed(2) + ' -> ' + V.len(V.sub(A2[o.aj], b)).toFixed(2));
}
function hit(o) {
  // o: {t, atk, mv, mo, aj, def, re, rk, ro, dj, gap, p, c:[cx,cz,ax], push:[dt, D, dcx, dcz, dax], imp:{...}}
  M[o.mv](o.atk, o.t, o.mo);
  if (o.re) { if (o.re === 'slip') M.slip(o.def, o.t, o.rk, o.ro); else if (o.re === 'block' || o.re === 'duck') M[o.re](o.def, o.t, o.ro); else M[o.re](o.def, o.t, o.rk, o.ro); }
  const snappable = o.p && /^(hd|an)[LR]$/.test(o.aj); let sol;
  for (let i = 0; i < (snappable ? 3 : 1); i++) {
    sol = SM.solveD(o.t, o.c[2], o.atk, o.aj, o.def, o.dj, o.gap === undefined ? 0.22 : o.gap);
    put(o.t, o.c[0], o.c[1], o.c[2], sol.D, o.ease);
    if (snappable) snap(o);
  }
  S.log.push(o.mv + '@' + o.t + ' D=' + sol.D.toFixed(2) + ' gap=' + sol.g.toFixed(2));
  if (o.push) put(o.t + o.push[0], o.c[0] + (o.push[2] || 0), o.c[1] + (o.push[3] || 0), o.c[2] + (o.push[4] || 0), o.push[1], 'out');
  if (o.p) S.impacts.push(Object.assign({ t: o.t, who: o.def, j: o.dj, p: o.p, ring: o.p >= 1.2 }, o.imp || {}));
  return sol;
}
const G = (who, t, o) => M.guard(who, t, o || {});
const sub = (t0, t1, text, color) => S.subs.push({ t0, t1, text, color });
const speed = (t, dur) => S.speedLines.push({ t, dur: dur || 0.3 });

/* ================= ACT 0 : ESTABLISH (0 - 3.4) ================= */
G('red', 0); G('blue', 0);
T.path('red', 0, 8.4, 1.4); T.path('blue', 0, -4.6, -1.7);
G('red', 3.3); G('blue', 3.3);

/* ================= ACT 1 : EMBER WALKS IN (3.3 - 10.4) ================= */
// Volt waits in front of the Beacon; Ember crosses the roof (distance-driven gait, scarf trailing)
T.path('red', 3.3, 8.4, 1.4);
T.path('red', 5.0, 6.3, 1.0, 'in'); T.path('red', 7.6, 2.2, 0.0, 'lin'); T.path('red', 9.4, -0.2, -0.6, 'out');
T.path('blue', 9.4, -4.6, -1.7);
// Ember walks with a loose swing and a slight head-down brooding posture
T.key('red', 3.3, { swing: 1, plant: 0, hp: 14, lean: 12, crouch: 0.04 }, 'io');
T.key('red', 4.2, { swing: 1, plant: 0, hp: 12, lean: 12, crouch: 0.04, hL: [0.1, -0.1, -0.2], hR: [0.1, -0.1, 0.2] }, 'io');
T.key('red', 9.0, { swing: 1, plant: 0, hp: 10, lean: 8, crouch: 0.06, hL: [0.1, -0.1, -0.2], hR: [0.1, -0.1, 0.2] }, 'io');
T.key('red', 9.9, { plant: 0, hp: 4, lean: 8 }, 'io');
// Volt: slow breathing guard, turns his head only; shoulders drop as she gets closer
T.key('blue', 5.5, { crouch: 0.06, lean: 6, hp: 2 }, 'io'); T.key('blue', 9.4, { crouch: 0.1, lean: 8, hp: 3 }, 'io');

/* ================= ACT 2 : MEMORY (10.4 - 14.1) - friendly spar, sepia ================= */
S.flashbacks.push({ t0: 10.5, t1: 14.0 });
(function () {
  // memory: they step in and clasp right hands, two years earlier (hands meet in the middle)
  const ax = -2.6;
  put(10.45, -2.1, -1.0, ax, 3.6, 'io'); put(12.2, -2.1, -1.0, ax, 0.95, 'io'); put(13.4, -2.1, -1.0, ax, 0.95, 'lin'); put(14.4, -2.1, -1.0, ax, 3.0, 'io');
  const hs = { hR: [0.55, 0.2, 0.0], crouch: 0.04, lean: 4, hL: [0.2, 0.0, -0.2], plant: 1, fL: [0.3, 0, -0.18], fR: [-0.25, 0, 0.18] };
  for (const w of ['red', 'blue']) { G(w, 10.5, { hp: 0 }); T.key(w, 12.3, hs, 'io'); T.key(w, 13.3, hs, 'lin'); T.key(w, 14.3, { hp: 4 }, 'io'); }
  M.grab('blue', 'R', 'hdR', 12.25, 13.4);
  sub(10.9, 13.3, '"Two years ago, we trained here."', '#ffe2b0');
})();

/* ================= ACT 3 : THE ASK (14.4 - 15.9) ================= */
sub(14.4, 15.8, 'EMBER:  "Turn it off, Volt."', '#ff8d98');
sub(15.0, 16.6, 'VOLT:  "Then Lumen dies."', '#9fdcff');

/* ================= ACT 4 : TRADING BLOWS (16.2 - 24.9) ================= */
const AX0 = -2.9;                      // axis red->blue at fight start (red on the right side of the screen's world)
put(14.4, -2.1, -1.0, AX0 - 0.2, 3.0); put(15.9, -2.1, -1.0, AX0, 1.8, 'io');
// A1 jab / block
hit({ t: 16.30, atk: 'red', mv: 'jab', aj: 'hdL', def: 'blue', re: 'block', dj: 'hdL', gap: 0.22, p: 0.9, c: [-2.0, -1.0, AX0], mo: {} });
// A2 cross vs slip (whiff) then Volt hook counter
hit({ t: 17.15, atk: 'red', mv: 'cross', aj: 'hdR', def: 'blue', re: 'slip', rk: 1, dj: 'headC', gap: 0.42, p: 0, c: [-2.0, -1.0, AX0 + 0.15] });
hit({ t: 17.85, atk: 'blue', mv: 'hook', aj: 'hdL', def: 'red', re: 'hitFace', rk: 1.1, dj: 'headC', p: 1.2, c: [-2.1, -1.0, AX0 + 0.3], push: [0.4, 1.7, 0.1, 0.0, 0.1], imp: { frame: true } });
// A3 Ember knee to the gut
hit({ t: 18.95, atk: 'red', mv: 'knee', aj: 'knR', def: 'blue', re: 'hitGut', rk: 1.2, dj: 'pel', p: 1.3, c: [-2.3, -1.1, AX0 + 0.4], push: [0.45, 1.7, -0.1, 0.0, 0], mo: { chain: true } });
// A4 roundhouse vs duck (whiff, big whoosh) then Volt uppercut
hit({ t: 20.0, atk: 'red', mv: 'roundhouse', aj: 'anR', def: 'blue', re: 'duck', dj: 'headC', gap: 0.5, p: 0, c: [-2.3, -1.1, AX0 + 0.6] });
hit({ t: 20.95, atk: 'blue', mv: 'upper', aj: 'hdR', def: 'red', re: 'hitUpper', rk: 1.4, dj: 'headC', p: 1.9, c: [-2.4, -1.2, AX0 + 0.8], push: [0.6, 2.9, 0.4, 0.2, 0.2], imp: { ring: true, frame: true } });
G('red', 22.0, { air: 0 }); G('red', 22.45, {});
speed(20.95, 0.35);
// A5 Ember sweeps Volt (he falls), then stands over him
M.sweep('red', 22.7); G('red', 23.5);
S.embers.push({ who: 'red', t0: 22.6, t1: 43.8 });
(function () {
  const sol = SM.solveD(22.7, AX0 + 0.8, 'red', 'anR', 'blue', 'anL', 0.18); S.log.push('sweep D=' + sol.D.toFixed(2) + ' gap=' + sol.g.toFixed(2));
  put(22.0, -2.4, -1.2, AX0 + 0.9, 2.3, 'io'); put(22.7, -2.4, -1.2, AX0 + 0.9, sol.D, 'io'); put(23.2, -2.4, -1.2, AX0 + 0.9, 1.7, 'out');
  M.fly('blue', 22.7, { apex: 0.45, dur: 0.45, spin: -88 }); M.lie('blue', 23.35); M.lie('blue', 24.0);
  S.impacts.push({ t: 22.75, who: 'blue', j: 'anL', p: 1.2, ring: false });
  S.impacts.push({ t: 23.2, who: 'blue', j: 'mid', p: 1.0, ground: true });
  M.getUp('blue', 24.0, { dur: 1.0 });
  T.path('blue', 23.5, -3.3, -2.0, 'out'); T.path('blue', 25.0, -3.5, -2.0);
  T.key('red', 23.6, { hp: 8, lean: 10, hL: [0.1, -0.15, -0.2], hR: [0.1, -0.15, 0.2], crouch: 0.06 }, 'io');   // looking down at him
})();
sub(23.5, 25.0, 'EMBER:  "Stay down."', '#ff8d98');

/* ================= ACT 5 : THE AERIAL, THE THROW, THE TANK (25.2 - 31.5) ================= */
// B1 Volt rises and lands a jumping roundhouse; Ember blocks and skids
(function () {
  const t = 26.0;
  hit({ t, atk: 'blue', mv: 'roundhouse', mo: { over: { air: 0.55 } }, aj: 'anR', def: 'red', re: 'block', dj: 'hdL', gap: 0.2, p: 1.4, c: [-3.2, -1.8, AX0 + 0.5], push: [0.5, 2.3, 0.7, 0.2, 0.0], imp: { ring: true } });
  G('blue', t + 0.9, { air: 0 });
  // keep Volt landing softly after the kick
  T.key('blue', t + 0.5, { fR: [0.2, 0.1, 0.1], lean: 8, plant: 0.6, air: 0 }, 'in');
})();
// B2 Ember grabs him by the shoulder and throws him into the water tank
(function () {
  const ax = AX0 + 0.5;
  put(26.9, -2.4, -1.7, ax, 2.0, 'io'); put(27.45, -2.1, -1.6, ax, 1.05, 'io'); put(27.95, -1.7, -1.6, ax, 1.0, 'lin');
  const gp = { hR: [0.50, 0.25, 0.22], lean: 16, crouch: 0.2, twist: 8, plant: 1, fL: [0.34, 0, -0.18], fR: [-0.3, 0, 0.2], hL: [0.3, 0.2, -0.2] };
  T.key('red', 26.9, {}, 'io'); T.key('red', 27.45, gp, 'io');
  T.key('red', 27.95, { hR: [0.46, 0.55, 0.30], lean: 26, crouch: 0.3, twist: -34, fwd: 0.3, plant: 1, hL: [0.28, 0.3, -0.3], stretch: 1.1, fL: [0.38, 0, -0.18], fR: [-0.3, 0, 0.2] }, 'snap');
  T.key('red', 28.7, { hR: [0.5, 0.4, 0.3], lean: 22, crouch: 0.22, twist: -28, fwd: 0.22, plant: 1 }, 'out');
  G('red', 29.5);
  M.grab('red', 'R', 'shR', 27.5, 28.0);
  // Volt braces, is grabbed, then flies ~4.5 m into the tank (one and a quarter backflips, ends lying)
  T.key('blue', 27.0, { lean: 10, crouch: 0.1 }, 'io'); T.key('blue', 27.5, { lean: -4, hp: -10, crouch: 0.14, hL: [0.2, 0.3, -0.4], hR: [0.1, 0.3, 0.45], plant: 1 }, 'io');
  M.fly('blue', 27.95, { apex: 1.9, dur: 1.0, spin: -448 }); M.lie('blue', 29.1);
  T.path('blue', 27.95, -0.65, -1.6, 'io'); T.path('blue', 29.0, TANK.x - 0.6, TANK.z + 0.6, 'lin');
  T.path('red', 29.5, -0.2, -1.4, 'out');
  S.impacts.push({ t: T_TANK, who: 'blue', j: 'mid', p: 3, ring: true, ground: true, frame: true });
  speed(T_TANK - 0.1, 0.45);
  M.getUp('blue', 30.3, { dur: 0.95 });
  T.path('blue', 30.3, TANK.x - 0.6, TANK.z + 0.6); T.path('blue', 31.3, TANK.x - 1.3, TANK.z + 1.0, 'io');
  sub(27.3, 28.7, 'EMBER:  "You can\'t protect it from me!"', '#ff8d98');
})();

/* ================= ACT 6 : THE SPRINT THROUGH THE FLOOD (30.3 - 36.9) ================= */
(function () {
  // Ember sprints across the flooded roof (arcing path, wet splashes), flying knee
  const ax = Math.atan2(TANK.z + 1.0 + 1.4, (TANK.x - 1.3) - (-0.2)) ;
  T.path('red', 29.5, -0.2, -1.4); T.path('red', 31.4, 3.1, -2.2, 'in'); T.path('red', 31.9, 3.4, -2.4, 'out');
  T.key('red', 29.9, { swing: 1, plant: 0, lean: 18, crouch: 0.18, hp: 6 }, 'io'); T.key('red', 30.9, { swing: 1, plant: 0, lean: 22, crouch: 0.2 }, 'in');
  const c = [(TANK.x - 1.3 + 3.0) / 2 + 0.3, -1.6, 0.0 + 0.1];
  hit({ t: 31.95, atk: 'red', mv: 'knee', mo: { over: { air: 0.25 } }, aj: 'knR', def: 'blue', re: 'hitGut', rk: 1.5, dj: 'pel', p: 1.8, c: [c[0], c[1], -0.35], push: [0.5, 2.1, 0.5, -0.3, 0], imp: { ring: true, ground: true } });
  hit({ t: 32.95, atk: 'red', mv: 'cross', aj: 'hdR', def: 'blue', re: 'hitFace', rk: 1.3, dj: 'headC', p: 1.5, c: [c[0] + 0.5, c[1] - 0.4, -0.3], push: [0.4, 1.8, 0.2, -0.3, 0], mo: { chain: true } });
  // Volt turns: blocks the follow-up, then hits back with a hook-cross
  hit({ t: 34.0, atk: 'red', mv: 'hook', aj: 'hdL', def: 'blue', re: 'block', dj: 'hdR', gap: 0.2, p: 1.0, c: [c[0] + 0.7, c[1] - 0.5, -0.25] });
  hit({ t: 34.75, atk: 'blue', mv: 'cross', aj: 'hdR', def: 'red', re: 'hitFace', rk: 1.5, dj: 'headC', p: 1.6, c: [c[0] + 0.5, c[1] - 0.3, -0.2], push: [0.35, 1.7, -0.4, 0.3, 0], imp: { ring: true } });
  hit({ t: 35.55, atk: 'blue', mv: 'jab', aj: 'hdL', def: 'red', re: 'hitFace', rk: 1.0, dj: 'headC', p: 1.0, c: [c[0] - 0.3, c[1], -0.25], push: [0.3, 1.8, -0.7, 0.2, 0], mo: { chain: true } });
  hit({ t: 36.2, atk: 'blue', mv: 'roundhouse', aj: 'anR', def: 'red', re: 'hitSide', rk: 1.3, dj: 'chest', gap: 0.2, p: 2.3, c: [c[0] - 1.2, c[1] + 0.3, -0.2], imp: { ring: true, frame: true } });
  // the kick launches Ember across the roof into the Beacon tower
  M.fly('red', 36.2, { apex: 1.2, dur: 0.9, spin: -88 }); M.lie('red', 37.35);
  speed(36.2, 0.4);
})();

/* ================= ACT 7 : THE BEACON (36.2 - 43.9) ================= */
(function () {
  // Ember skids back to the tower base (path), crashes
  T.path('red', 36.3, 2.6, -1.8, 'out'); T.path('red', 37.35, TOWER.x + 1.35, TOWER.z + 0.95, 'io');
  T.path('blue', 36.5, 1.6, -1.1); T.path('blue', 38.8, TOWER.x + 4.3, TOWER.z + 2.4, 'io');
  S.impacts.push({ t: 37.35, who: 'red', j: 'mid', p: 2.6, ring: true, ground: true, frame: true });
  // Volt walks to her: slow, heavy, no run (weight)
  T.key('blue', 36.9, { swing: 1, plant: 0, hp: 10, lean: 14, crouch: 0.1, hL: [0.1, -0.1, -0.2], hR: [0.1, -0.1, 0.2] }, 'io'); T.key('blue', 38.6, { swing: 1, plant: 0, lean: 12, crouch: 0.08, hp: 8 }, 'io'); G('blue', 39.1);
  M.getUp('red', 37.9, { dur: 1.0 });
  sub(38.0, 39.6, 'VOLT:  "It was never a weapon."', '#9fdcff');
  // Ember reaches up into the socket and tears the Core out
  T.key('red', 38.95, { lean: 16, crouch: 0.2, hR: [0.5, 0.6, 0.25], hL: [0.3, 0.2, -0.2], plant: 1, fL: [0.34, 0, -0.18], fR: [-0.3, 0, 0.2] }, 'io');
  T.key('red', 39.5, { lean: 4, crouch: 0.04, hR: [0.25, 1.0, 0.28], hL: [0.2, 0.3, -0.25], plant: 1, hp: -4 }, 'io');
  T.key('red', T_PULL, { lean: -10, crouch: 0.0, hR: [0.2, 1.05, 0.26], hp: -6, plant: 1, stretch: 1.12 }, 'snap');
  T.key('red', T_PULL + 0.4, { lean: 12, crouch: 0.1, hR: [0.4, 0.4, 0.3], hL: [0.3, 0.2, -0.2], plant: 1, hp: 4 }, 'out');
  T.path('red', 38.9, TOWER.x + 1.0, TOWER.z + 0.35, 'io'); T.path('red', 40.6, TOWER.x + 1.4, TOWER.z + 0.9, 'io');
  T.key('blue', 40.6, { lean: 18, crouch: 0.2, twist: 14, hR: [0.15, 0.2, 0.2], plant: 1 }, 'in');
  // Volt tackles the arm: the Core is knocked loose, tossed high across the roof
  T.path('blue', 39.3, TOWER.x + 3.0, TOWER.z + 1.9, 'io'); T.path('blue', 40.55, TOWER.x + 2.2, TOWER.z + 1.6, 'in'); T.path('blue', 41.1, TOWER.x + 2.0, TOWER.z + 1.4, 'out');
  S.impacts.push({ t: 40.65, who: 'red', j: 'hdR', p: 1.8, ring: true, frame: true });
  M.hitFace('red', 40.65, 0.8); G('red', 41.5);
  speed(40.65, 0.4);
  // the race: both sprint to the falling Core
  T.path('red', 41.2, TOWER.x + 1.6, TOWER.z + 1.1); T.path('red', 42.3, -1.2, -0.9, 'in'); T.path('red', 43.4, -0.95, -0.9, 'out');
  T.path('blue', 41.5, TOWER.x + 2.0, TOWER.z + 1.4); T.path('blue', 42.3, -2.0, -1.1, 'in'); T.path('blue', 43.4, -2.35, -1.0, 'out');
  T.key('red', 41.3, { swing: 1, plant: 0, lean: 20, crouch: 0.2 }, 'io'); T.key('red', 42.5, { swing: 1, plant: 0, lean: 18, crouch: 0.16 }, 'io');
  T.key('blue', 41.6, { swing: 1, plant: 0, lean: 20, crouch: 0.2 }, 'io'); T.key('blue', 42.5, { swing: 1, plant: 0, lean: 18, crouch: 0.16 }, 'io');
  sub(42.5, 43.7, 'BOTH:  "LET GO!"', '#ffffff');
  // the clash: both throw a cross at the Core, fists meet in the middle
  const axc = -0.12;
  const clash = (who) => M.cross(who, T_SHATTER - 0.0, { next: true });
  clash('red'); clash('blue');
  const sol = SM.solveD(T_SHATTER, axc, 'red', 'hdR', 'blue', 'hdR', 0.11); S.log.push('clash D=' + sol.D.toFixed(2) + ' gap=' + sol.g.toFixed(2));
  put(43.3, -1.65, -1.0, axc, 2.2, 'io'); put(T_SHATTER, -1.65, -1.0, axc, sol.D, 'in');
  S.clashJ = sol;
  // blast: both fly backwards in opposite directions (end lying down)
  M.fly('red', T_SHATTER, { apex: 1.5, dur: 0.9, spin: -448 }); M.fly('blue', T_SHATTER, { apex: 1.5, dur: 0.9, spin: -448 });
  put(T_SHATTER + 0.06, -1.65, -1.0, axc, sol.D + 0.3, 'out'); put(T_SHATTER + 1.0, -1.65, -1.0, axc, sol.D + 7.4, 'out');
  M.lie('red', T_SHATTER + 1.05); M.lie('blue', T_SHATTER + 1.05); M.lie('red', 48.0); M.lie('blue', 47.0);
  S.impacts.push({ t: T_SHATTER, who: 'red', j: 'hdR', p: 4, ring: true, ground: true, frame: true, expl: true, color: '#cfe8ff' });
  S.impacts.push({ t: T_SHATTER + 1.0, who: 'red', j: 'mid', p: 1.5, ground: true, ring: false });
  S.impacts.push({ t: T_SHATTER + 1.0, who: 'blue', j: 'mid', p: 1.5, ground: true, ring: false });
  S.whiteCuts.push({ t: T_SHATTER, dur: 0.5 });
})();

/* ================= ACT 8 : AFTERMATH (44.9 - 57) ================= */
(function () {
  // dark. rain. Volt rises first, kneels, then walks to Ember and offers his hand (the memory handshake, answered)
  M.getUp('blue', 47.1, { dur: 1.2 });
  T.path('blue', 48.4, -1.65 + 3.75, -1.0 - 1.0, 'io'); T.path('blue', 51.0, 0.9, -1.45, 'io');
  M.getUp('red', 49.6, { dur: 1.3 });
  put(51.3, 2.0, -1.5, PI * 0.0 - 0.4, 1.5, 'io');
  const hand = { hR: [0.62, 0.25, 0.1], crouch: 0.1, lean: 14, plant: 1, fL: [0.3, 0, -0.18], fR: [-0.25, 0, 0.18] };
  T.key('blue', 51.4, hand, 'io'); T.key('blue', 52.8, hand, 'lin');
  T.key('red', 51.9, { hR: [0.5, 0.2, 0.1], crouch: 0.1, lean: 10, hp: 12 }, 'io'); T.key('red', 52.9, { hR: [0.5, 0.2, 0.1], crouch: 0.1, lean: 10, hp: 8 }, 'lin');
  G('red', 55.0, { hp: 6 }); G('blue', 55.0, { hp: 6 });
  sub(46.0, 48.2, '...the lights are gone.', '#bcc7ff');
  sub(52.0, 54.0, 'VOLT:  "Now we find a new light."', '#9fdcff');
})();
// final
sub(51.6, 52.6, '', '#fff');
G('red', S.duration); G('blue', S.duration);

/* ---------------- Beacon core path ---------------- */
function coreAt(t) {
  const out = { vis: true, pos: SOCKET, glow: 1, cracked: false, shards: null };
  if (t < T_PULL) { out.pos = SOCKET; out.glow = 1; return out; }
  if (t < T_PULL + 0.55) { const J = SM.evalChar('red', t, { noScarf: true, noAttach: true }); out.pos = V.lerp(SOCKET, J.hdR, SM.smooth((t - T_PULL) / 0.25)); out.glow = 0.9; return out; }
  // knocked loose at 40.65 -> tossed in an arc, lands at (G)
  const t0 = 40.65, G0 = [-1.35, 0.3, -0.95];
  if (t < T_LAND) { const J = SM.evalChar('red', t0, { noScarf: true, noAttach: true }), p0 = J.hdR, u = (t - t0) / (T_LAND - t0);
    out.pos = [p0[0] + (G0[0] - p0[0]) * u, p0[1] + (G0[1] - p0[1]) * u + 4.3 * 4 * u * (1 - u), p0[2] + (G0[2] - p0[2]) * u]; out.glow = 0.85; out.cracked = u > 0.85; return out; }
  // resting & rising to the clash point (hover between the two fists)
  if (t < T_SHATTER) { const jr = SM.evalChar('red', t, { noScarf: true, noAttach: true }), jb = SM.evalChar('blue', t, { noScarf: true, noAttach: true });
    const mid = V.lerp(jr.hdR, jb.hdR, 0.5), u = SM.smooth((t - T_LAND - 0.2) / (T_SHATTER - T_LAND - 0.2));
    out.pos = V.lerp(G0, mid, u); out.glow = 0.9 + 0.8 * u; out.cracked = true; return out; }
  const tau = t - T_SHATTER; out.vis = false; out.cracked = false;
  if (tau < 1.6) { const jr = SM.evalChar('red', T_SHATTER, { noScarf: true, noAttach: true }), jb = SM.evalChar('blue', T_SHATTER, { noScarf: true, noAttach: true }), c = V.lerp(jr.hdR, jb.hdR, 0.5);
    out.shards = []; for (let i = 0; i < 26; i++) { const a = i * 2.399, el = ((i * 37) % 17) / 17 * 1.2 - 0.2, sp = 2.5 + ((i * 53) % 11) / 11 * 6;
      const d = [Math.cos(a) * Math.cos(el), Math.sin(el) + 0.2, Math.sin(a) * Math.cos(el)]; const p = [c[0] + d[0] * sp * tau, Math.max(0.03, c[1] + d[1] * sp * tau - 4.9 * tau * tau), c[2] + d[2] * sp * tau];
      const tl = V.norm([d[0], d[1] - tau * 3, d[2]]); out.shards.push([p, V.madd(p, tl, -0.25 * (1 - tau / 1.6))]); } }
  return out;
}

/* ---------------- environment config ---------------- */
S.env = {
  roof: { hx: 9, hz: 6 }, tower: TOWER, tank: { x: TANK.x, z: TANK.z, breakT: T_TANK },
  blackout: { t0: T_SHATTER, speed: 26 },
  beacon: [[0, 1], [37.2, 1], [37.45, 0.55], [38.9, 0.55], [39.0, 0.9], [T_PULL, 0.85], [T_PULL + 0.25, 0.12], [T_SHATTER, 0.12], [T_SHATTER + 0.12, 0]],
  rain: [[0, 0.5], [9, 0.6], [24, 0.95], [44, 1], [52, 0.75], [57, 0.6]],
  cityLight: [[0, 1], [T_SHATTER, 1], [T_SHATTER + 5, 0.12], [57, 0.1]],
  lightning: [0.6, 9.15, 24.7, 33.6, 41.7, 47.0, 53.0], bolts: true,
  cityGlowCut: T_SHATTER,
  beaconAlive: t => t < T_SHATTER, coreAt,
};

/* ---------------- cameras ---------------- */
// keys: [t_rel, yaw, pitch, dist, fov, roll, ox, oy, oz]; yaw is relative to the red->blue axis (0 = side view, +90 = behind Volt, -90 = behind Ember)
const sh = (t0, t1, focus, keys, o) => S.shots.push(Object.assign({ t0, t1, focus, keys }, o || {}));
sh(0, 3.3, [-1.5, 1.6, -1.2], [[0, 28, 22, 20, 1000, 0], [3.3, 14, 9, 14, 1000, -1.5]]);                           // crane down: city + rooftop
sh(3.3, 5.3, [-2.0, 1.3, -1.3], [[0, 78, 10, 8.5, 1200, 0], [2.0, 70, 8, 7.0, 1200, 1]]);                   // behind Volt, Ember in the distance
sh(5.3, 7.7, 'red', [[0, 16, -5, 3.0, 1500, 0, 0, -0.5, 0], [2.4, 6, -2, 3.7, 1500, 0, 0, 0.1, 0]]);                // low tracking on Ember's boots
sh(7.7, 9.0, 'redHead', [[0, 78, 0, 2.4, 1700, -2], [1.3, 68, 2, 2.1, 1700, 0]]);                                 // Ember eyes
sh(9.0, 10.5, 'blueHead', [[0, -78, 0, 2.4, 1700, 2], [1.5, -68, 2, 2.1, 1700, 0]]);                               // Volt eyes
sh(10.5, 12.3, null, [[0, 4, 4, 5.4, 1300, 0], [1.8, -8, 3, 4.6, 1300, 0]]);                                          // memory: side
sh(12.3, 14.2, 'red.hdR', [[0, 12, 0, 2.6, 1700, 0], [1.9, 8, 2, 2.2, 1700, 0]]);                                  // memory: clasped hands
sh(14.2, 16.2, null, [[0, -62, 7, 4.8, 1250, 0], [2.0, -55, 7, 4.4, 1250, 0]]);                                     // OTS behind Ember
sh(16.2, 18.4, null, [[0, 12, 4, 5.6, 1250, 0], [2.2, -4, 5, 5.0, 1250, 0]]);                                       // trade blows side
sh(18.4, 19.7, null, [[0, 18, 3, 4.6, 1300, 0], [1.3, 10, 4, 4.2, 1300, 0]]);                                       // knee reaction
sh(19.7, 21.7, null, [[0, 28, -5, 4.8, 1300, 3], [2.0, 48, 0, 4.4, 1300, -2]]);                                     // roundhouse + upper (low angle)
sh(21.7, 24.2, 'red', [[0, 150, 14, 6.5, 1150, 0], [2.5, 170, 10, 5.5, 1150, 0]]);                                    // Ember rises/sweep, rage embers
sh(24.2, 25.6, 'blue', [[0, 30, -10, 3.4, 1350, 0], [1.4, 24, 5, 3.0, 1350, 0]]);                                  // Volt up
sh(25.6, 27.0, null, [[0, 0, 0, 5.6, 1250, 0], [1.4, 12, 6, 4.8, 1250, 0]]);                                        // jumping kick (side)
sh(27.0, 27.95, null, [[0, 14, 3, 4.3, 1350, 0], [0.95, 22, 5, 3.9, 1350, 0]]);                                     // the grab
sh(27.95, 29.0, 'blue', [[0, 8, 4, 6.6, 1100, 0], [1.05, 4, 6, 6.2, 1100, 0]]);                                          // the throw (arc, side view)
sh(29.0, 31.0, 'blue', [[0, 40, -3, 6.0, 1150, 0], [2.0, 22, 6, 5.2, 1150, 0]]);                                    // tank burst
sh(31.0, 33.5, null, [[0, 5, 3, 5.2, 1250, 0], [2.5, -12, 4, 4.6, 1250, 0]]);                                       // flood sprint, knee, cross
sh(33.5, 36.0, null, [[0, 25, 5, 4.2, 1350, 0], [2.5, 3, 3, 3.9, 1350, 0]]);                                        // hook / cross / jab barrage
sh(36.0, 37.6, null, [[0, 0, 4, 6.5, 1150, 0], [1.6, 0, 7, 10, 1000, 0]]);                                          // roundhouse launches Ember
sh(37.6, 39.0, 'red', [[0, -20, -8, 3.2, 1350, 0], [1.4, -12, 0, 3.0, 1350, 0]]);                                  // Ember gets up at tower
sh(39.0, 40.6, 'red.hdR', [[0, 30, 8, 3.1, 1500, 0], [1.6, 20, 12, 2.5, 1650, 0]]);                                // she grabs the Core
sh(40.6, 42.0, null, [[0, 0, 10, 5.2, 1200, 0], [1.4, 10, 20, 6.2, 1200, 0]]);                                      // Core tossed
sh(42.0, 43.95, [-1.65, 1.15, -1.0], [[0, 30, 5, 5.2, 1250, 0], [1.95, 390, 8, 3.5, 1450, 0]]);                         // 360 orbit as the two close in on the Core
sh(43.95, 44.9, 'red', [[0, 12, 3, 6.2, 1150, 0], [0.95, 28, 6, 6.8, 1100, 0]]);                                      // blast: Ember thrown
sh(44.9, 45.6, 'blue', [[0, -20, 6, 5.5, 1150, 0], [0.7, -10, 8, 5.0, 1150, 0]]);                                          // Volt lands
sh(45.6, 49.2, [-1.65, 0.2, -1.0], [[0, 0, 80, 12, 1000, 0], [3.6, 40, 70, 10, 1000, 0]], { abs: true });             // overhead: both lie in the dark
sh(49.2, 52.0, null, [[0, 20, 8, 6.5, 1150, 0], [2.8, -10, 6, 5.5, 1150, 0]]);                                      // Volt walks to Ember
sh(52.0, 54.4, null, [[0, -12, -3, 4.4, 1350, 0], [2.4, -6, -1, 4.0, 1350, 0]]);                                    // the hand
sh(54.4, 57, [-1.0, 4.2, -1.4], [[0, 8, 6, 8.5, 1100, 0], [2.6, 8, 12, 20, 950, 0]]);                               // rise: city dark

// tighten the fight coverage so the fighters fill the frame (cinematic, readable)
S.shots.forEach(x => { if (x.t0 >= 16.2 && x.t1 <= 36.1 && !x.abs) x.keys.forEach(k => { if (k[3] > 3.6) k[3] *= 0.8; }); });

/* ---------------- titles ---------------- */
S.cards.push({ t0: 1.4, t1: 3.2, text: 'STICK LEAGUE', size: 70, spacing: 22, y: 190, color: '#bfc9ff', glow: '#5b6cff', sub: 'PRESENTS', subSize: 26 });
S.cards.push({ t0: 7.9, t1: 9.0, text: 'EMBER', size: 150, spacing: 14, y: 880, color: '#ff6d7c', glow: '#ff3b4e', sub: 'THE FLAME', subColor: '#ffb0b8' });
S.cards.push({ t0: 9.2, t1: 10.5, text: 'VOLT', size: 150, spacing: 14, y: 880, color: '#7fd0ff', glow: '#3bb4ff', sub: 'THE KEEPER', subColor: '#b5e3ff' });
S.cards.push({ t0: 10.6, t1: 12.2, text: 'TWO YEARS AGO', size: 54, spacing: 16, y: 190, color: '#ffe2b0', glow: '#ffb347' });
S.cards.push({ t0: 53.6, t1: 57.0, text: 'HOLLOWLIGHT', size: 190, spacing: 18, y: 470, color: '#ffffff', glow: '#7a8cff', sub: 'STICK LEAGUE  -  EPISODE 1', subSize: 34 });
S.fades.push({ t: 0, dur: 1.6, to: 'in' }); S.fades.push({ t: 55.6, dur: 1.4, to: 'out', hold: 1 });

SM.setStory(S);
return S;
};
