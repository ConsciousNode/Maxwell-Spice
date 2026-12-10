// Provenance: MAXWELL-SPICE audit harness (Kehai Interim, 2026-12-10, MIT). Loads <script id="ms-core"> from ../index.html (or $MS).
const fs=require('fs'); const M=require('./parse.js');
function run(label, patch) {
  const b=M.parseSpecctraDSN_v9(fs.readFileSync(process.argv[2],'utf8'), process.argv[2]); if (patch) patch(b);
  const r=M.RealUnitRouter.route(b, { seed: 42, maxPasses: 40, maxTimeMs: 300000 });
  const d=M.RealUnitDRC.check(b, { maxDetails: 1e9 });
  const all=d.clearances||[]; const short=all.filter(c=>c.requiredUm-c.measuredUm<=0.11).length;
  console.log(`${label}: pitch ${r.pitchUm}, router clean ${r.clean} viol ${r.violating} unrouted ${r.unrouted} (${r.stoppedBy}); DRC opens ${d.opensCount}, clearance ${d.clearanceCount} (listed ${all.length}, of which within 0.1 um of the rule: ${short}), pad ${d.padClearanceCount}, via-via ${d.viaViaClearanceCount}`);
  return b;
}
run('as delivered');
// the rule rounded the other way: clearance 150.1 -> grid must be >= 300.1; emulate Math.ceil by nudging the rule to 151
run('clearance rule 151 um (pitch 301)', b => { b.rules.clearanceUm = 151; });
