/* STICKMAN STUDIO - cinematic camera: shots with hard cuts, keyed orbit/dolly relative to the fight axis */
var SM = globalThis.SM = globalThis.SM || {};
(function () {
'use strict';
const V = SM.V, W = 1920, H = 1080;
SM.W = W; SM.H = H;
SM.cam = { cp: [0, 2, 10], f: [0, 0, -1], r: [1, 0, 0], u: [0, 1, 0], fov: 1500, roll: 0, tgt: [0, 1, 0], shot: 0 };

function keyed(keys, t) {          // keys: [t, ...values]
  const n = keys.length; if (t <= keys[0][0]) return keys[0].slice(1); if (t >= keys[n - 1][0]) return keys[n - 1].slice(1);
  let i = 0; while (!(t >= keys[i][0] && t < keys[i + 1][0])) i++;
  const a = keys[i], b = keys[i + 1], u = SM.smooth((t - a[0]) / (b[0] - a[0]));
  return a.slice(1).map((v, j) => v + (b[j + 1] - v) * u);
}
SM.camSetup = function (t) {
  const shots = SM.story.shots; let sh = shots[0], si = 0;
  for (let i = 0; i < shots.length; i++) if (t >= shots[i].t0) { sh = shots[i]; si = i; }
  const tt = Math.min(t, sh.t1 - 1e-4);
  const [yaw, pitch, dist, fov, roll, ox, oy, oz] = keyed(sh.keys.map(k => [k[0] + sh.t0, ...k.slice(1)]), tt);
  // focus point
  let foc;
  const jr = SM.evalChar('red', t, { noScarf: true }), jb = SM.evalChar('blue', t, { noScarf: true });
  const mid = [(jr.pel[0] + jb.pel[0]) / 2, (jr.pel[1] + jb.pel[1]) / 2, (jr.pel[2] + jb.pel[2]) / 2];
  if (typeof sh.focus === 'string' && sh.focus.includes('.')) { const [w, j] = sh.focus.split('.'); foc = (w === 'red' ? jr : jb)[j]; }
  else if (sh.focus === 'red') foc = jr.chest; else if (sh.focus === 'blue') foc = jb.chest;
  else if (sh.focus === 'redHead') foc = jr.headC; else if (sh.focus === 'blueHead') foc = jb.headC;
  else if (Array.isArray(sh.focus)) foc = sh.focus; else foc = V.lerp(jr.chest, jb.chest, 0.5);
  foc = [foc[0] + (ox || 0), foc[1] + (oy || 0), foc[2] + (oz || 0)];
  // axis angle red->blue for relative yaw
  const ax = Math.atan2(jb.R[2] - jr.R[2], jb.R[0] - jr.R[0]);
  const yawW = (sh.abs ? yaw : yaw * Math.PI / 180 - ax * (sh.rel === false ? 0 : 1) * 1) ;
  const th = sh.abs ? yaw * Math.PI / 180 : yawW, ph = pitch * Math.PI / 180;
  let shake = 0, kick = 0;
  for (const e of SM.story.impacts) { const tau = t - e.t; if (tau >= 0 && tau < 1.4) { shake += 0.045 * e.p * Math.exp(-tau * 6.5); kick += 0.028 * e.p * Math.exp(-tau * 9); } }
  const nx = Math.sin(t * 93.1) + Math.sin(t * 57.3 + 1), ny = Math.sin(t * 71.7 + 2) + Math.sin(t * 113.9);
  const sway = sh.handheld === undefined ? 0.012 : sh.handheld;
  const f = [-Math.sin(th) * Math.cos(ph), -Math.sin(ph), -Math.cos(th) * Math.cos(ph)];
  let r = [-f[2], 0, f[0]]; const rl = Math.hypot(r[0], r[2]); r = [r[0] / rl, 0, r[2] / rl];
  const u = V.cross(r, f);
  const hx = Math.sin(t * 0.7) * sway * dist + nx * shake, hy = Math.sin(t * 0.93 + 2) * sway * dist * 0.7 + ny * shake;
  const tgt = V.add(V.add(foc, V.mul(r, hx)), V.mul(u, hy));
  const cp = V.madd(tgt, f, -dist);
  if (cp[1] < 0.25) cp[1] = 0.25;
  SM.cam = { cp, f, r, u, fov: fov * (1 + kick), roll: (roll || 0) * Math.PI / 180 + 0.01 * shake * nx, tgt, shot: si };
};
SM.proj = function (p) {
  const c = SM.cam, v = [p[0] - c.cp[0], p[1] - c.cp[1], p[2] - c.cp[2]];
  const z = v[0] * c.f[0] + v[1] * c.f[1] + v[2] * c.f[2]; if (z < 0.25) return null;
  return [W / 2 + c.fov * (v[0] * c.r[0] + v[1] * c.r[1] + v[2] * c.r[2]) / z, H / 2 - c.fov * (v[0] * c.u[0] + v[1] * c.u[1] + v[2] * c.u[2]) / z, z];
};
})();
