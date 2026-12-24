const K = (...a) => a; // [t,{cam}] list
const C = (t, d, o = {}) => [t, { d, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, ...o }];
const SCRIM = 'linear-gradient(rgba(0,0,0,.6),rgba(0,0,0,.3) 420px,transparent 700px),radial-gradient(ellipse at 50% 50%,transparent 55%,rgba(0,0,0,.5))';
const GRIDP = (c) => `linear-gradient(${c} 3px,transparent 3px) 0 0/140px 140px,linear-gradient(90deg,${c} 3px,transparent 3px) 0 0/140px 140px`;
