// Provenance: MAXWELL-SPICE audit harness (Kehai Interim, 2026-12-10, MIT). Loads <script id="ms-core"> from ../index.html (or $MS).
const fs=require('fs'),vm=require('vm');const h=fs.readFileSync(process.env.MS || __dirname + '/../index.html','utf8');
const s=h.match(/<script id="ms-core">([\s\S]*?)<\/script>/)[1];const sb={globalThis:{},console};sb.globalThis=sb;vm.runInNewContext(s,sb);
const M=sb.MSCore; console.log('exports:', Object.keys(M).join(' ')); console.log('core hash', M.fnv1aUTF8(s).toString(16));
const t0=Date.now(); const st=M.runV9SelfTests(); console.log('selftests', ((Date.now()-t0)/1000).toFixed(1)+'s');
for (const r of st.results||st) console.log((r.pass?'PASS':'FAIL'), r.id, r.name, '|', String(r.detail).slice(0,140));
