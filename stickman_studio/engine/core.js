/* STICKMAN STUDIO - core rig, IK, pose-to-pose keys, gait, secondary motion.
   Pure JS (no DOM) so the same code runs in the browser renderer and in Node (audio-event extraction). */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const R2D = Math.PI / 180;
const V = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]],
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  mul: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  len: a => Math.hypot(a[0], a[1], a[2]),
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  lerp: (a, b, u) => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u],
  madd: (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k],
};
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const smooth = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
const EASE = {
  lin: u => u, io: smooth, in: u => u * u, out: u => 1 - Math.pow(1 - u, 3),
  snap: u => 1 - Math.pow(1 - u, 5), slow: u => Math.pow(u, 4),
  back: u => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); },
  hold: u => (u < 1 ? 0 : 1),
};
SM.V = V; SM.clamp = clamp; SM.lerp = lerp; SM.smooth = smooth; SM.EASE = EASE; SM.R2D = R2D;

/* ---------- pose schema ----------
   scalars: fwd/lat root-offset of pelvis (m), crouch (m), lean/roll/twist/pyaw/hy/hp/flip/face (deg),
            air (m), grounded/plant/swing 0..1, stretch (limb over-extension)
   vectors: hL/hR hand targets in CHEST space [fwd, up, side(+right)], fL/fR foot targets in ROOT space [fwd, height, side] */
const SC = ['fwd', 'lat', 'crouch', 'lean', 'roll', 'twist', 'pyaw', 'hy', 'hp', 'air', 'flip', 'grounded', 'plant', 'swing', 'face', 'stretch'];
const VC = ['hL', 'hR', 'fL', 'fR'];
const BASE = { fwd: 0, lat: 0, crouch: 0.08, lean: 8, roll: 0, twist: 0, pyaw: 0, hy: 0, hp: 4, air: 0, flip: 0, grounded: 1,
  plant: 0, swing: 0, face: 0, stretch: 1,
  hL: [0.42, 0.12, -0.20], hR: [0.32, 0.20, 0.14], fL: [0.34, 0, -0.16], fR: [-0.30, 0, 0.18] };
function P(o) {
  const p = {}; for (const k of SC) p[k] = BASE[k]; for (const k of VC) p[k] = BASE[k].slice();
  if (o) for (const k in o) p[k] = Array.isArray(o[k]) ? o[k].slice() : o[k];
  return p;
}
function blend(a, b, u) {
  const r = {}; for (const k of SC) r[k] = a[k] + (b[k] - a[k]) * u;
  for (const k of VC) r[k] = V.lerp(a[k], b[k], u); return r;
}
SM.P = P; SM.BASE = BASE;

/* ---------- tracks ---------- */
function findSeg(arr, t) {
  let lo = 0, hi = arr.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (arr[m].t <= t) lo = m; else hi = m; }
  return [arr[lo], arr[hi]];
}
function poseAt(keys, t) {
  const n = keys.length;
  if (t <= keys[0].t) return keys[0].pose; if (t >= keys[n - 1].t) return keys[n - 1].pose;
  const [a, b] = findSeg(keys, t);
  return blend(a.pose, b.pose, EASE[b.ease || 'io']((t - a.t) / (b.t - a.t)));
}
function pathAt(path, t) {
  const n = path.length;
  if (t <= path[0].t) return [path[0].x, 0, path[0].z]; if (t >= path[n - 1].t) return [path[n - 1].x, 0, path[n - 1].z];
  const [a, b] = findSeg(path, t); const u = EASE[b.ease || 'io']((t - a.t) / (b.t - a.t));
  return [lerp(a.x, b.x, u), 0, lerp(a.z, b.z, u)];
}
SM.pathAt = (who, t) => pathAt(SM.story.tracks[who].path, t);

/* ---------- story binding & caches ---------- */
SM.prep = function () {
  for (const w of ['red', 'blue']) {
    const tr = SM.story.tracks[w];
    tr.keys.sort((a, b) => a.t - b.t); tr.path.sort((a, b) => a.t - b.t);
    for (const arr of [tr.keys, tr.path]) for (let i = arr.length - 2; i >= 0; i--) if (arr[i + 1].t - arr[i].t < 1e-3) arr.splice(i, 1);
  }
};
SM.setStory = function (story) {
  SM.story = story; SM.prep();
  for (const w of ['red', 'blue']) {
    const tr = story.tracks[w];
    // arc length table (120 Hz) used to drive foot cycles from distance travelled (no skating)
    const dt = 1 / 120, n = Math.ceil(story.duration / dt) + 2, arc = new Float32Array(n);
    let prev = pathAt(tr.path, 0);
    for (let i = 1; i < n; i++) { const c = pathAt(tr.path, i * dt); arc[i] = arc[i - 1] + Math.hypot(c[0] - prev[0], c[2] - prev[2]); prev = c; }
    tr.arc = arc;
  }
  SM.resetSim();
};
function arcAt(who, t) {
  const a = SM.story.tracks[who].arc, x = clamp(t * 120, 0, a.length - 2), i = Math.floor(x);
  return a[i] + (a[i + 1] - a[i]) * (x - i);
}

/* ---------- 2-bone IK (with controlled over-extension for squash & stretch) ---------- */
function ik2(S, T, l1, l2, pole, stretchMax) {
  let d = V.sub(T, S), dist = V.len(d); const dir = V.norm(d);
  let k = 1; const reach = (l1 + l2) * 0.999;
  if (dist > reach) k = Math.min(dist / reach, stretchMax || 1);
  const L1 = l1 * k, L2 = l2 * k, maxD = (L1 + L2) * 0.9995, dd = Math.min(dist, maxD);
  const a = (L1 * L1 - L2 * L2 + dd * dd) / (2 * dd), h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  let pv = V.sub(pole, V.mul(dir, V.dot(pole, dir)));
  if (V.len(pv) < 1e-4) pv = [0, 0, 1];
  pv = V.norm(pv);
  const mid = V.add(V.madd(S, dir, a), V.mul(pv, h));
  return { mid, end: V.madd(S, dir, dd) };
}

/* ---------- body dimensions (metres) ---------- */
const DIM = { hipH: 0.90, thigh: 0.47, shin: 0.47, upper: 0.34, fore: 0.34, torso: 0.56, shoulder: 0.20, hip: 0.11, head: 0.19, neck: 0.10 };
SM.DIM = DIM;
function rodrigues(v, axis, ang) {
  const c = Math.cos(ang), s = Math.sin(ang);
  return V.add(V.add(V.mul(v, c), V.mul(V.cross(axis, v), s)), V.mul(axis, V.dot(axis, v) * (1 - c)));
}
const angTo = (a, b) => Math.atan2(b[2] - a[2], b[0] - a[0]);
SM.angTo = angTo;

/* ---------- character evaluation ---------- */
SM.evalChar = function (who, t, opts) {
  opts = opts || {};
  const S = SM.story, tr = S.tracks[who], ot = S.tracks[who === 'red' ? 'blue' : 'red'];
  const p = poseAt(tr.keys, t), R = pathAt(tr.path, t), O = pathAt(ot.path, t);
  const psi = angTo(R, O) + p.face * R2D;
  const h = 1 / 60, R1 = pathAt(tr.path, t + h), R0 = pathAt(tr.path, t - h);
  const v = [(R1[0] - R0[0]) / (2 * h), 0, (R1[2] - R0[2]) / (2 * h)];
  const Ra = pathAt(tr.path, t + 2 * h), Rb = pathAt(tr.path, t - 2 * h);
  const va = [(Ra[0] - R1[0]) / h, 0, (Ra[2] - R1[2]) / h], vb = [(R0[0] - Rb[0]) / h, 0, (R0[2] - Rb[2]) / h];
  const acc = [(va[0] - vb[0]) / (2 * h), 0, (va[2] - vb[2]) / (2 * h)];
  const F = [Math.cos(psi), 0, Math.sin(psi)], Up = [0, 1, 0], Sd = [-Math.sin(psi), 0, Math.cos(psi)];
  const speed = Math.hypot(v[0], v[2]), fwdv = V.dot(v, F), sidev = V.dot(v, Sd), accF = V.dot(acc, F);
  const wg = smooth(speed / 0.7) * (1 - p.plant) * (p.air > 0.05 ? 0 : 1);
  const dl = speed > 0.05 ? [fwdv / speed, 0, sidev / speed] : [1, 0, 0];
  const sArc = arcAt(who, t), seed = who === 'red' ? 0 : 1.7;

  // procedural layers: breathing, weight shift, bounce, lean into motion
  const breath = (1 - wg) * (1 - p.plant * 0.6);
  let crouch = p.crouch + 0.012 * Math.sin(6.283 * 0.85 * t + seed) * breath;
  let lat = p.lat + 0.022 * Math.sin(6.283 * 0.4 * t + seed * 1.3) * breath;
  let lean = p.lean + clamp(fwdv * 3.2, -7, 13) * (0.35 + 0.65 * (1 - p.plant)) - clamp(accF * 0.55, -9, 9);
  let twist = p.twist + 1.6 * Math.sin(6.283 * 0.85 * t + seed) * breath;
  const Lc = speed > 2.6 ? 1.7 : 1.15, Sg = 0.6 * Lc;
  const ph = i => { const x = sArc / Lc + (i ? 0.5 : 0); return x - Math.floor(x); };
  if (wg > 0.01) crouch += 0.03 * wg * (0.5 - 0.5 * Math.cos(4 * Math.PI * ph(0)));
  const feet = {};
  ['fL', 'fR'].forEach((k, i) => {
    let f = p[k].slice();
    if (wg > 0.001) {
      const q = ph(i); let off, lift;
      if (q < 0.6) { off = 0.5 * Sg * (1 - 2 * (q / 0.6)); lift = 0; }
      else { const u = (q - 0.6) / 0.4; off = -0.5 * Sg + Sg * smooth(u); lift = Math.sin(Math.PI * u) * (0.15 + 0.03 * Math.min(speed, 4)); }
      f = V.lerp(f, [f[0] + dl[0] * off, f[1] + lift, f[2] + dl[2] * off], wg);
    }
    feet[k] = f;
  });
  const hands = { hL: p.hL.slice(), hR: p.hR.slice() };
  if (p.swing > 0.01 && wg > 0.01) {
    const a = Math.sin(6.283 * sArc / Lc) * wg * p.swing;
    hands.hL = [hands.hL[0] - dl[0] * 0.22 * a, hands.hL[1] + 0.04 * Math.abs(a), hands.hL[2] - dl[2] * 0.22 * a];
    hands.hR = [hands.hR[0] + dl[0] * 0.22 * a, hands.hR[1] + 0.04 * Math.abs(a), hands.hR[2] + dl[2] * 0.22 * a];
  }

  // pelvis / spine / chest
  const pYaw = psi + p.pyaw * R2D, cYaw = psi + (p.pyaw + twist) * R2D;
  const Fp = [Math.cos(pYaw), 0, Math.sin(pYaw)], Sp = [-Math.sin(pYaw), 0, Math.cos(pYaw)];
  const Fc0 = [Math.cos(cYaw), 0, Math.sin(cYaw)];
  const pel = [R[0] + F[0] * p.fwd + Sd[0] * lat, DIM.hipH - crouch + p.air, R[2] + F[2] * p.fwd + Sd[2] * lat];
  const th = lean * R2D, rl = p.roll * R2D;
  const sdir = V.norm(V.add(V.add(V.mul(Up, Math.cos(th) * Math.cos(rl)), V.mul(Fp, Math.sin(th))), V.mul(Sp, Math.sin(rl))));
  const tl = DIM.torso * (1 + (p.stretch - 1) * 0.5);
  const chest = V.madd(pel, sdir, tl);
  const Fc = V.norm(V.sub(Fc0, V.mul(sdir, V.dot(Fc0, sdir)))), Sc = V.cross(Fc, sdir);
  const mid = V.add(V.madd(pel, sdir, tl * 0.5), V.mul(Fc, 0.012 * lean * 0.1));
  const shR = V.madd(chest, Sc, DIM.shoulder), shL = V.madd(chest, Sc, -DIM.shoulder);
  const hpR = V.madd(pel, Sp, DIM.hip), hpL = V.madd(pel, Sp, -DIM.hip);
  const neck = V.madd(chest, sdir, DIM.neck);
  const hyaw = psi + p.hy * R2D, Fh = [Math.cos(hyaw), 0, Math.sin(hyaw)];
  const hp = p.hp * R2D, Uh = V.norm(V.add(V.mul(sdir, 0.5), V.mul(Up, 0.5)));
  const hdir = V.norm(V.add(V.mul(Uh, Math.cos(hp)), V.mul(Fh, Math.sin(hp))));
  const headC = V.madd(neck, hdir, DIM.head + 0.05);
  const toW = (o, loc) => V.add(V.add(V.madd(o, Fc, loc[0]), V.mul(sdir, loc[1])), V.mul(Sc, loc[2]));
  const strMax = p.stretch;
  const polA = side => V.norm(V.add(V.add(V.mul(sdir, -1), V.mul(Sc, side * 0.45)), V.mul(Fc, -0.25)));
  let tR = toW(chest, hands.hR), tL = toW(chest, hands.hL);
  if (SM.attachments && !opts.noAttach) for (const a of SM.attachments) {      // grabs: hand follows opponent's joint
    if (a.who !== who || t < a.t0 - 0.08 || t > a.t1 + 0.08) continue;
    const w = smooth((t - a.t0 + 0.08) / 0.08) * (1 - smooth((t - a.t1) / 0.08));
    const tw = a.fn ? a.fn(t) : SM.evalChar(who === 'red' ? 'blue' : 'red', t, { noScarf: true, noAttach: true })[a.joint];
    if (a.hand === 'R') tR = V.lerp(tR, tw, w); else tL = V.lerp(tL, tw, w);
  }
  const aR = ik2(shR, tR, DIM.upper, DIM.fore, polA(1), 1.12 * strMax);
  const aL = ik2(shL, tL, DIM.upper, DIM.fore, polA(-1), 1.12 * strMax);
  const gnd = (f) => [R[0] + F[0] * f[0] + Sd[0] * f[2], f[1] + p.air, R[2] + F[2] * f[0] + Sd[2] * f[2]];
  const polL = side => V.norm(V.add(V.mul(Fp, 1), V.mul(Sp, side * 0.12)));
  const lR = ik2(hpR, gnd(feet.fR), DIM.thigh, DIM.shin, polL(1), 1.1 * strMax);
  const lL = ik2(hpL, gnd(feet.fL), DIM.thigh, DIM.shin, polL(-1), 1.1 * strMax);
  const toeOf = (kn, an) => V.madd(an, V.norm(V.add(V.mul(Fp, 0.6), V.mul(V.norm(V.sub(an, kn)), 0.4))), 0.13);

  const J = { who, R, psi, pel, mid, chest, neck, headC, hr: DIM.head, shL, shR, hpL, hpR,
    elL: aL.mid, hdL: aL.end, elR: aR.mid, hdR: aR.end, knL: lL.mid, anL: lL.end, knR: lR.mid, anR: lR.end,
    Fc, Uc: sdir, Sc, Fh, Fp, speed, wg, p };
  J.toeL = toeOf(J.knL, J.anL); J.toeR = toeOf(J.knR, J.anR);

  // whole-body rotation (flips / knockdowns) around the pelvis, then ground solve
  const pts = ['mid', 'chest', 'neck', 'headC', 'shL', 'shR', 'hpL', 'hpR', 'elL', 'hdL', 'elR', 'hdR', 'knL', 'anL', 'knR', 'anR', 'toeL', 'toeR'];
  if (Math.abs(p.flip) > 0.3) {
    const ang = -p.flip * R2D;
    for (const k of pts) J[k] = V.add(pel, rodrigues(V.sub(J[k], pel), Sd, ang));
    for (const k of ['Fc', 'Uc', 'Sc', 'Fh', 'Fp']) J[k] = rodrigues(J[k], Sd, ang);
  }
  let minY = 1e9;
  for (const k of ['anL', 'anR', 'toeL', 'toeR', 'knL', 'knR', 'hdL', 'hdR', 'elL', 'elR', 'mid']) minY = Math.min(minY, J[k][1] - 0.03);
  minY = Math.min(minY, J.headC[1] - J.hr);
  const shift = minY < 0 ? -minY : (p.grounded > 0.5 && p.air < 0.02 && minY > 0.0 && minY < 0.25 ? -minY : 0);
  if (shift) { for (const k of pts) J[k] = [J[k][0], J[k][1] + shift, J[k][2]]; J.pel = [pel[0], pel[1] + shift, pel[2]]; }
  J.vel = v;
  if (!opts.noScarf) J.scarf = SM.scarfNodes(who, t);
  return J;
};

/* ---------- secondary motion: verlet scarf (stateful, advanced in fixed steps) ---------- */
const SIM = { t: -1, red: null, blue: null };
const NS = 8, SEG = 0.12;
SM.resetSim = function () { SIM.t = -1; SIM.red = null; SIM.blue = null; };
function simInit(who) {
  const J = SM.evalChar(who, 0, { noScarf: true }), a = V.madd(J.neck, J.Fc, -0.04), nodes = [];
  for (let i = 0; i < NS; i++) nodes.push({ p: V.madd(a, J.Fc, -SEG * i), q: V.madd(a, J.Fc, -SEG * i) });
  return nodes;
}
function simStep(who, t, dt) {
  const J = SM.evalChar(who, t, { noScarf: true }), nodes = SIM[who];
  const anchor = V.madd(J.neck, J.Fc, -0.04);
  const wind = [-1.6 + 0.8 * Math.sin(t * 1.3), 0.15, 0.9 * Math.sin(t * 0.9 + 1)];
  nodes[0].p = anchor; nodes[0].q = anchor;
  for (let i = 1; i < NS; i++) {
    const n = nodes[i], vel = V.mul(V.sub(n.p, n.q), 0.97);
    n.q = n.p; n.p = V.add(V.add(n.p, vel), V.mul(V.add([0, -4.5, 0], V.mul(wind, 1.0 + i * 0.08)), dt * dt));
  }
  for (let it = 0; it < 5; it++) {
    nodes[0].p = anchor;
    for (let i = 1; i < NS; i++) {
      const a = nodes[i - 1], b = nodes[i], d = V.sub(b.p, a.p), l = V.len(d) || 1e-6, diff = (l - SEG) / l;
      if (i === 1) b.p = V.madd(b.p, d, -diff); else { a.p = V.madd(a.p, d, diff * 0.5); b.p = V.madd(b.p, d, -diff * 0.5); }
      if (b.p[1] < 0.03) b.p = [b.p[0], 0.03, b.p[2]];
    }
  }
}
SM.scarfNodes = function (who, t) {
  if (SIM.t < 0 || t < SIM.t - 1e-6) { SIM.red = simInit('red'); SIM.blue = simInit('blue'); SIM.t = 0; }
  const dt = 1 / 120;
  while (SIM.t + dt <= t + 1e-9) { SIM.t += dt; simStep('red', SIM.t, dt); simStep('blue', SIM.t, dt); }
  return SIM[who].map(n => n.p.slice());
};

/* Solve the root distance D (axis angle ax) at time ti so that att.aj lands 'want' metres from def.dj -> hits always connect */
SM.solveD = function (ti, ax, att, aj, def, dj, want) {
  SM.prep(); const S = SM.story, sv = { red: S.tracks.red.path, blue: S.tracks.blue.path };
  for (const w of ['red', 'blue']) if (!S.tracks[w].arc) S.tracks[w].arc = new Float32Array(Math.ceil(S.duration * 120) + 3);
  let best = null;
  for (let D = 0.4; D <= 2.8; D += 0.02) {
    S.tracks.red.path = [{ t: 0, x: 0, z: 0 }]; S.tracks.blue.path = [{ t: 0, x: D * Math.cos(ax), z: D * Math.sin(ax) }];
    const jr = SM.evalChar('red', ti, { noScarf: true, noAttach: true }), jb = SM.evalChar('blue', ti, { noScarf: true, noAttach: true });
    const A = (att === 'red' ? jr : jb)[aj], B = (def === 'red' ? jr : jb)[dj], g = V.len(V.sub(A, B)), err = Math.abs(g - (want || 0.22));
    if (!best || err < best.err) best = { D, err, g };
  }
  S.tracks.red.path = sv.red; S.tracks.blue.path = sv.blue; return best;
};

/* ---------- authoring helpers (used by moves.js / story) ---------- */
SM.T = {
  key(who, t, o, ease) { SM.story.tracks[who].keys.push({ t, ease: ease || 'io', pose: P(o) }); },
  path(who, t, x, z, ease) { SM.story.tracks[who].path.push({ t, x, z, ease: ease || 'io' }); },
};
})();
