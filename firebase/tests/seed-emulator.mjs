// يضع config/public في المحاكي متجاوزاً القواعد (Authorization: Bearer owner) ويُنشئ حساب المديرة التجريبي.
import fs from 'node:fs';
const P = 'demo-jolie', base = `http://127.0.0.1:8080/v1/projects/${P}/databases/(default)/documents`;
const enc = (v) => v === null ? { nullValue: null } : typeof v === 'string' ? { stringValue: v } : typeof v === 'boolean' ? { booleanValue: v }
  : typeof v === 'number' ? (Number.isInteger(v) ? { integerValue: String(v) } : { doubleValue: v })
  : Array.isArray(v) ? { arrayValue: { values: v.map(enc) } } : { mapValue: { fields: Object.fromEntries(Object.entries(v).map(([k, x]) => [k, enc(x)])) } };
const cfg = JSON.parse(fs.readFileSync('seed-config.json', 'utf8'));
const mode = process.argv[2] || 'closed'; // closed | open
if (mode === 'open') { cfg.offerFrom = Date.now() - 7200000; cfg.offerTo = Date.now() - 3600000; }
const r = await fetch(`${base}/config/public`, { method: 'PATCH', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer owner' }, body: JSON.stringify({ fields: Object.fromEntries(Object.entries(cfg).map(([k, v]) => [k, enc(v)])) }) });
console.log('config', r.status);
const a = await fetch('http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/accounts:signUp?key=x', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: 'admin@test.local', password: 'test-pass-123' }) });
console.log('admin user', a.status);
