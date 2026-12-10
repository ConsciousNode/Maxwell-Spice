// Provenance: MAXWELL-SPICE audit harness (Kehai Interim, 2026-12-10, MIT). Loads <script id="ms-core"> from ../index.html (or $MS).
const fs=require('fs'); const M=require('./parse.js');
const [dsn, out, maxMs, passes] = [process.argv[2], process.argv[3], +(process.argv[4]||60000), +(process.argv[5]||6)];
const b=M.parseSpecctraDSN_v9(fs.readFileSync(dsn,'utf8'), dsn);
console.log('board', b.name, 'pads', b.pads.length, 'nets', b.nets.length, 'layers', b.layers.map(l=>l.name+':'+l.type+(l.planeNet?'='+l.planeNet:'')).join(' '), 'rules', JSON.stringify(b.rules), 'locked wires', b.lockedWires.length, 'vias', b.lockedVias.length);
if (out.endsWith('empty.ses')) { b.routedWires=[]; b.routedVias=[]; fs.writeFileSync(out, M.exportSpecctraSES_v9(b)); process.exit(0); }
const t0=Date.now(); const r=M.RealUnitRouter.route(b, { seed: 42, maxPasses: passes, maxTimeMs: maxMs });
const keep = {}; for (const k of Object.keys(r)) if (typeof r[k] !== 'object') keep[k]=r[k];
console.log('route', ((Date.now()-t0)/1000).toFixed(1)+'s', JSON.stringify(keep));
fs.writeFileSync(out, M.exportSpecctraSES_v9(b)); console.log('wires', b.routedWires.length, 'vias', b.routedVias.length);
