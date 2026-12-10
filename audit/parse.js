// Provenance: MAXWELL-SPICE audit harness (Kehai Interim, 2026-12-10, MIT). Loads <script id="ms-core"> from ../index.html (or $MS).
const fs=require('fs'),vm=require('vm');const h=fs.readFileSync(process.env.MS || __dirname + '/../index.html','utf8');
const s=h.match(/<script id="ms-core">([\s\S]*?)<\/script>/)[1];const sb={globalThis:{},console};sb.globalThis=sb;vm.runInNewContext(s,sb);const M=sb.MSCore;
module.exports=M;
if (require.main===module){ const f=process.argv[2]; const t0=Date.now(); const b=M.parseSpecctraDSN_v9(fs.readFileSync(f,'utf8'),f);
 console.log(f, ((Date.now()-t0)/1000).toFixed(1)+'s', 'keys:', Object.keys(b).join(','));
 for (const k of Object.keys(b)) { const v=b[k]; if (Array.isArray(v)) console.log(' ',k,'array',v.length, JSON.stringify(v[0]).slice(0,200)); else if (v && typeof v==='object') console.log(' ',k,'obj', JSON.stringify(v).slice(0,200)); else console.log(' ',k,v); } }
