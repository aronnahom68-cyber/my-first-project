/* STICKMAN STUDIO - move library. Every move = anticipation -> strike (snap) -> contact hold -> follow-through -> recovery.
   Times are relative to ti = the moment of contact. Poses are full keys (omitted channels fall back to the guard stance). */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const T = SM.T;
const GUARD = {};
function run(who, ti, steps, o) {
  o = o || {}; const n = steps.length; let pre = 0, rec = 0;
  while (pre < n && steps[pre][1] === GUARD) pre++;
  while (rec < n - pre && (steps[n - 1 - rec][1] === GUARD || steps[n - 1 - rec][3] === 'rec')) rec++;
  steps.forEach(([dt, p, e], i) => {
    if (o.chain && i < pre) return; if (o.next && i >= n - rec) return;
    const pose = p === GUARD ? Object.assign({}, o.over || {}) : Object.assign({}, p, o.over || {});
    T.key(who, ti + dt, pose, e);
  });
}
const M = SM.M = {};

M.guard = (who, t, o, e) => T.key(who, t, o || GUARD, e);

M.jab = (who, ti, o) => run(who, ti, [
  [-0.30, GUARD],
  [-0.12, { hL: [0.20, 0.10, -0.24], twist: -6, lean: 10, crouch: 0.12, fwd: -0.04, hp: 6, plant: 0.5 }, 'io'],
  [-0.02, { hL: [0.62, 0.36, -0.14], twist: 6, lean: 14, fwd: 0.10, crouch: 0.12, plant: 1, fL: [0.46, 0, -0.16] }, 'snap'],
  [0.00, { hL: [0.80, 0.42, -0.12], twist: 10, lean: 15, fwd: 0.16, crouch: 0.12, plant: 1, fL: [0.50, 0, -0.16], stretch: 1.12 }, 'snap'],
  [0.06, { hL: [0.80, 0.42, -0.12], twist: 10, lean: 15, fwd: 0.16, crouch: 0.12, plant: 1, fL: [0.50, 0, -0.16], stretch: 1.12 }, 'lin'],
  [0.17, { hL: [0.70, 0.38, -0.13], twist: 7, lean: 13, fwd: 0.12, crouch: 0.11, plant: 1, fL: [0.48, 0, -0.16] }, 'out'],
  [0.36, GUARD, 'io'],], o);

M.cross = (who, ti, o) => run(who, ti, [
  [-0.36, GUARD],
  [-0.17, { hR: [0.12, 0.14, 0.17], twist: 12, pyaw: 8, lean: 12, crouch: 0.14, fwd: -0.06, fR: [-0.34, 0, 0.2], plant: 0.6 }, 'io'],
  [-0.03, { hR: [0.60, 0.36, 0.30], twist: -10, pyaw: -4, lean: 18, fwd: 0.14, crouch: 0.16, plant: 1, fR: [-0.24, 0.06, 0.24], fL: [0.44, 0, -0.14] }, 'snap'],
  [0.00, { hR: [0.74, 0.42, 0.42], twist: -18, pyaw: -10, lean: 22, fwd: 0.26, crouch: 0.18, plant: 1, fR: [-0.18, 0.10, 0.24], fL: [0.52, 0, -0.14], hL: [0.30, 0.26, -0.12], stretch: 1.12 }, 'snap'],
  [0.07, { hR: [0.74, 0.42, 0.42], twist: -18, pyaw: -10, lean: 22, fwd: 0.26, crouch: 0.18, plant: 1, fR: [-0.18, 0.10, 0.24], fL: [0.52, 0, -0.14], hL: [0.30, 0.26, -0.12], stretch: 1.12 }, 'lin'],
  [0.20, { hR: [0.70, 0.40, 0.46], twist: -22, pyaw: -12, lean: 20, fwd: 0.22, crouch: 0.17, plant: 1, fR: [-0.2, 0.06, 0.24], fL: [0.5, 0, -0.14], hL: [0.3, 0.26, -0.12] }, 'out'],
  [0.44, GUARD, 'io'],], o);

M.hook = (who, ti, o) => run(who, ti, [
  [-0.38, GUARD],
  [-0.18, { hL: [0.28, 0.24, -0.62], twist: -18, pyaw: 10, lean: 12, crouch: 0.18, fwd: -0.04, plant: 0.6, roll: -4 }, 'io'],
  [-0.05, { hL: [0.56, 0.34, -0.62], twist: 8, pyaw: 4, lean: 14, crouch: 0.17, fwd: 0.08, plant: 1, fL: [0.42, 0, -0.14] }, 'snap'],
  [0.00, { hL: [0.60, 0.40, -0.56], twist: 32, pyaw: 14, lean: 16, crouch: 0.16, fwd: 0.12, plant: 1, fL: [0.42, 0, -0.12], stretch: 1.1, roll: 4 }, 'snap'],
  [0.07, { hL: [0.60, 0.40, -0.56], twist: 32, pyaw: 14, lean: 16, crouch: 0.16, fwd: 0.12, plant: 1, fL: [0.42, 0, -0.12], stretch: 1.1, roll: 4 }, 'lin'],
  [0.22, { hL: [0.54, 0.38, -0.46], twist: 40, pyaw: 18, lean: 15, crouch: 0.15, fwd: 0.10, plant: 1, fL: [0.42, 0, -0.12] }, 'out'],
  [0.46, GUARD, 'io'],], o);

M.upper = (who, ti, o) => run(who, ti, [
  [-0.34, GUARD],
  [-0.16, { hR: [0.20, -0.30, 0.18], crouch: 0.36, lean: 20, twist: 10, fwd: -0.04, plant: 1, fL: [0.38, 0, -0.18], fR: [-0.28, 0, 0.2] }, 'io'],
  [-0.02, { hR: [0.50, 0.50, 0.08], crouch: 0.2, lean: 6, twist: -10, air: 0.05, plant: 1, fL: [0.42, 0.04, -0.16], fR: [-0.26, 0.08, 0.2] }, 'snap'],
  [0.00, { hR: [0.60, 0.80, 0.05], crouch: 0.08, lean: -4, twist: -16, air: 0.10, plant: 1, hp: -8, stretch: 1.1, hL: [0.3, 0.3, -0.1], fL: [0.42, 0.06, -0.16], fR: [-0.24, 0.10, 0.2] }, 'snap'],
  [0.08, { hR: [0.60, 0.80, 0.05], crouch: 0.08, lean: -4, twist: -16, air: 0.13, plant: 1, hp: -8, stretch: 1.1, hL: [0.3, 0.3, -0.1], fL: [0.42, 0.08, -0.16], fR: [-0.24, 0.12, 0.2] }, 'lin'],
  [0.24, { hR: [0.60, 0.80, 0.05], crouch: 0.1, lean: -2, twist: -12, air: 0.04, plant: 1, hL: [0.3, 0.3, -0.1] }, 'out'],
  [0.52, GUARD, 'io'],], o);

M.roundhouse = (who, ti, o) => run(who, ti, [
  [-0.40, GUARD],
  [-0.20, { lean: 6, twist: 12, pyaw: -8, hL: [0.30, 0.20, -0.30], hR: [0.20, 0.12, 0.28], fL: [0.26, 0, -0.20], fR: [0.05, 0.45, 0.30], plant: 1, crouch: 0.12 }, 'io'],
  [-0.06, { fR: [0.55, 1.05, 0.20], lean: -8, twist: -20, pyaw: -40, hL: [0.10, 0.35, -0.62], hR: [0.0, 0.05, 0.55], fL: [0.18, 0, -0.22], plant: 1, crouch: 0.10 }, 'snap'],
  [0.00, { fR: [0.88, 1.34, -0.02], lean: -26, twist: -30, pyaw: -70, hL: [0.0, 0.40, -0.70], hR: [-0.10, 0.06, 0.62], fL: [0.10, 0, -0.24], crouch: 0.10, stretch: 1.1, plant: 1, hp: -4 }, 'snap'],
  [0.08, { fR: [0.88, 1.34, -0.02], lean: -26, twist: -30, pyaw: -70, hL: [0.0, 0.40, -0.70], hR: [-0.10, 0.06, 0.62], fL: [0.10, 0, -0.24], crouch: 0.10, stretch: 1.1, plant: 1, hp: -4 }, 'lin'],
  [0.24, { fR: [0.60, 1.0, -0.10], lean: -10, twist: -18, pyaw: -50, hL: [0.20, 0.30, -0.5], hR: [0.1, 0.1, 0.5], fL: [0.12, 0, -0.22], plant: 1 }, 'out'],
  [0.42, { fR: [0.20, 0.2, 0.1], lean: 6, pyaw: -10, plant: 0.6 }, 'io', 'rec'],
  [0.60, GUARD, 'io'],], o);

M.knee = (who, ti, o) => run(who, ti, [
  [-0.30, GUARD],
  [-0.14, { lean: 16, crouch: 0.16, hL: [0.50, 0.15, -0.15], hR: [0.50, 0.15, 0.15], fR: [-0.20, 0, 0.20], plant: 0.8 }, 'io'],
  [0.00, { fR: [0.40, 1.10, 0.08], lean: 22, crouch: 0.12, hL: [0.62, 0.10, -0.15], hR: [0.62, 0.10, 0.15], plant: 1, fL: [0.30, 0, -0.16], fwd: 0.2, hp: 10, stretch: 1.05 }, 'snap'],
  [0.09, { fR: [0.40, 1.10, 0.08], lean: 22, crouch: 0.12, hL: [0.62, 0.10, -0.15], hR: [0.62, 0.10, 0.15], plant: 1, fL: [0.30, 0, -0.16], fwd: 0.2, hp: 10 }, 'lin'],
  [0.32, GUARD, 'io'],], o);

M.sweep = (who, ti, o) => run(who, ti, [
  [-0.30, GUARD],
  [-0.14, { crouch: 0.58, lean: 16, roll: -6, hL: [0.30, -0.25, -0.35], hR: [0.20, -0.20, 0.35], fL: [0.10, 0, -0.30], fR: [-0.20, 0, 0.30], plant: 1 }, 'io'],
  [0.00, { crouch: 0.64, lean: 20, twist: -30, pyaw: -60, fR: [0.85, 0.10, 0.18], hL: [0.20, -0.30, -0.50], hR: [0.20, -0.30, 0.40], plant: 1, fL: [-0.05, 0, -0.35], stretch: 1.08 }, 'snap'],
  [0.10, { crouch: 0.64, lean: 20, twist: -30, pyaw: -70, fR: [0.85, 0.10, 0.18], hL: [0.20, -0.30, -0.50], hR: [0.20, -0.30, 0.40], plant: 1, fL: [-0.05, 0, -0.35] }, 'lin'],
  [0.32, { crouch: 0.5, pyaw: -100, twist: -20, fR: [0.5, 0.05, -0.5], hL: [0.2, -0.2, -0.5], hR: [0.2, -0.2, 0.4], plant: 1, fL: [-0.05, 0, -0.35] }, 'out'],
  [0.58, GUARD, 'io'],], o);

M.block = (who, ti, o) => { o = o || {}; run(who, ti, [
  [-0.30, GUARD],
  [-0.12, { hL: [0.34, 0.34, -0.12], hR: [0.38, 0.30, 0.12], crouch: 0.14, lean: 3, hp: 10, fL: [0.30, 0, -0.2], fR: [-0.34, 0, 0.2], plant: 1 }, 'io'],
  [0.00, { hL: [0.32, 0.36, -0.12], hR: [0.36, 0.32, 0.12], crouch: 0.18, lean: -2, hp: 12, fwd: -0.10, fL: [0.26, 0, -0.2], fR: [-0.38, 0, 0.2], plant: 1, twist: -4 }, 'snap'],
  [0.12, { hL: [0.30, 0.34, -0.12], hR: [0.34, 0.30, 0.12], crouch: 0.16, lean: 0, hp: 10, fwd: -0.14, fL: [0.28, 0, -0.2], fR: [-0.4, 0, 0.2], plant: 1 }, 'out'],
  [0.46, GUARD, 'io'],
], o); };

M.slip = (who, ti, dir, o) => run(who, ti, [   // dir: +1 right, -1 left
  [-0.24, GUARD],
  [-0.05, { lat: dir * 0.28, roll: dir * 14, crouch: 0.22, lean: 8, hp: 8, hL: [0.34, 0.20, -0.14], hR: [0.30, 0.2, 0.14], plant: 0.6 }, 'out'],
  [0.12, { lat: dir * 0.34, roll: dir * 16, crouch: 0.24, lean: 8, hp: 8, plant: 0.6 }, 'lin'],
  [0.40, GUARD, 'io'],
], o);

M.hitFace = (who, ti, k, o) => { k = k || 1; run(who, ti, [
  [-0.02, GUARD, 'io'],
  [0.00, GUARD, 'lin'],
  [0.07, { hp: -26 * k, lean: -10 * k, twist: -16 * k, pyaw: -6, fwd: -0.14 * k, crouch: 0.06, hL: [0.22, 0.38, -0.42], hR: [0.12, 0.30, 0.46], fL: [0.30, 0, -0.18], fR: [-0.34, 0, 0.20] }, 'snap'],
  [0.19, { hp: -30 * k, lean: -16 * k, twist: -20 * k, pyaw: -8, fwd: -0.22 * k, crouch: 0.05, hL: [0.14, 0.40, -0.52], hR: [0.06, 0.30, 0.52], fL: [0.30, 0.0, -0.18], fR: [-0.38, 0, 0.20] }, 'out'],
  [0.55, GUARD, 'io'],
], o); };

M.hitGut = (who, ti, k, o) => { k = k || 1; run(who, ti, [
  [-0.02, GUARD, 'io'],
  [0.00, GUARD, 'lin'],
  [0.07, { lean: 30 * k, crouch: 0.24 * k, hp: 12, twist: -6, fwd: -0.12, hL: [0.28, -0.30, -0.12], hR: [0.30, -0.28, 0.12], plant: 0.5 }, 'snap'],
  [0.23, { lean: 38 * k, crouch: 0.30 * k, hp: 16, twist: -8, fwd: -0.16, hL: [0.26, -0.34, -0.12], hR: [0.28, -0.32, 0.12], plant: 0.5 }, 'out'],
  [0.62, GUARD, 'io'],
], o); };

M.hitUpper = (who, ti, k, o) => { k = k || 1; run(who, ti, [
  [-0.02, GUARD, 'io'],
  [0.00, GUARD, 'lin'],
  [0.06, { hp: -44 * k, lean: -22 * k, twist: -10, fwd: -0.18, crouch: 0.02, air: 0.14 * k, hL: [0.2, 0.45, -0.5], hR: [0.1, 0.4, 0.5], fL: [0.3, 0.1, -0.18], fR: [-0.34, 0.08, 0.2], plant: 1 }, 'snap'],
], o); };
M.hitSide = (who, ti, k, o) => { k = k || 1; run(who, ti, [
  [-0.02, GUARD, 'io'],
  [0.00, GUARD, 'lin'],
  [0.07, { roll: 18 * k, lean: 20 * k, crouch: 0.22, twist: 22, hp: 8, fwd: -0.14, hL: [0.1, -0.2, -0.55], hR: [0.25, -0.1, 0.3], plant: 0.5 }, 'snap'],
  [0.23, { roll: 22 * k, lean: 26 * k, crouch: 0.26, twist: 26, hp: 10, fwd: -0.2, hL: [0.1, -0.25, -0.6], hR: [0.25, -0.15, 0.3], plant: 0.5 }, 'out'],
  [0.66, GUARD, 'io'],
], o); };

M.duck = (who, ti, o) => run(who, ti, [
  [-0.24, GUARD],
  [-0.05, { crouch: 0.52, lean: 22, hp: 12, hL: [0.30, 0.2, -0.2], hR: [0.30, 0.2, 0.2], fL: [0.40, 0, -0.26], fR: [-0.36, 0, 0.26], plant: 1 }, 'out'],
  [0.22, { crouch: 0.52, lean: 22, hp: 12, hL: [0.30, 0.2, -0.2], hR: [0.30, 0.2, 0.2], fL: [0.40, 0, -0.26], fR: [-0.36, 0, 0.26], plant: 1 }, 'lin'],
  [0.46, GUARD, 'io'],
], o);
M.hitBack = (who, ti, k, o) => { k = k || 1; run(who, ti, [
  [-0.02, GUARD, 'io'],
  [0.00, GUARD, 'lin'],
  [0.07, { lean: -6, hp: -24 * k, twist: 14, fwd: 0.16 * k, crouch: 0.05, hL: [0.1, 0.4, -0.55], hR: [0.1, 0.3, 0.55], plant: 0.4 }, 'snap'],
  [0.24, { lean: 6, hp: -10, twist: 8, fwd: 0.22 * k, crouch: 0.12, plant: 0.4 }, 'out'],
  [0.62, GUARD, 'io'],
], o); };
M.kneel = (who, t, o) => T.key(who, t, Object.assign({ crouch: 0.62, lean: 30, hp: 10, hL: [0.25, -0.35, -0.2], hR: [0.3, -0.1, 0.25], fL: [0.38, 0, -0.18], fR: [-0.34, 0, 0.2], plant: 1 }, o || {}), 'io');

/* knocked flying: t0 = contact, returns nothing; apex/landing driven by 'air' & 'flip' keys. dir=backwards tumble */
M.fly = (who, t0, o) => { o = o || {}; const A = o.apex || 1.6, d = o.dur || 0.9, spins = o.spin === undefined ? -300 : o.spin;
  run(who, t0, [
  [-0.02, GUARD, 'io'],
  [0.00, GUARD, 'lin'],
  [0.06, { hp: -34, lean: -22, flip: -12, air: 0.25, grounded: 0, hL: [0.1, 0.35, -0.55], hR: [0.05, 0.3, 0.55], fL: [0.2, 0.25, -0.2], fR: [-0.2, 0.15, 0.2], plant: 1 }, 'snap'],
  [0.06 + d * 0.5, { hp: -20, lean: -30, flip: spins * 0.55, air: A, grounded: 0, hL: [0.2, 0.4, -0.6], hR: [0.2, 0.4, 0.6], fL: [0.2, 0.6, -0.2], fR: [-0.1, 0.5, 0.2], plant: 1 }, 'out'],
  [0.06 + d, { hp: -10, lean: -10, flip: spins, air: 0.1, grounded: 0, hL: [0.3, 0.4, -0.6], hR: [0.3, 0.4, 0.6], fL: [0.2, 0.3, -0.2], fR: [-0.1, 0.2, 0.2], plant: 1 }, 'in'],
]); };

M.lie = (who, t, o) => T.key(who, t, Object.assign({ flip: -88, crouch: 0.85, lean: 0, hp: -4, hL: [0.1, -0.2, -0.5], hR: [0.1, -0.2, 0.5], fL: [0.1, 0, -0.2], fR: [0.0, 0, 0.2], plant: 1, grounded: 1 }, o || {}), 'snap');

M.getUp = (who, t0, o) => { o = o || {}; run(who, t0, [
  [0.00, { flip: -88, crouch: 0.85, lean: 0, hp: -4, hL: [0.1, -0.2, -0.5], hR: [0.1, -0.2, 0.5], plant: 1 }],
  [0.30, { flip: -50, crouch: 0.62, lean: 18, hp: 6, hL: [0.25, -0.1, -0.35], hR: [0.25, -0.1, 0.35], fL: [0.28, 0, -0.2], fR: [-0.25, 0, 0.2], plant: 1 }, 'io'],
  [0.58, { flip: -8, crouch: 0.52, lean: 28, hp: 8, hL: [0.35, 0.0, -0.25], hR: [0.35, 0.0, 0.25], fL: [0.36, 0, -0.18], fR: [-0.34, 0, 0.2], plant: 1 }, 'io'],
  [o.dur || 0.95, GUARD, 'io'],
]); };

/* hand-to-joint attachments (grabs). who's hand follows opponent's joint between t0 and t1 */
SM.attachments = SM.attachments || [];
M.grab = (who, hand, joint, t0, t1) => SM.attachments.push({ who, hand, joint, t0, t1 });
})();
