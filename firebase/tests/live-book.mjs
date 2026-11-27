// يحجز عبر REST كما تفعل الصفحة (للتجربة اللحظية): node tests/live-book.mjs <phone> <name> [pay]
const [phone, name, pay = 'cash'] = process.argv.slice(2);
const P = 'projects/demo-jolie/databases/(default)/documents';
const s = (v) => ({ stringValue: String(v) });
const d = new Date(Date.now() + 3 * 3600000 + 3 * 86400000).toISOString().slice(0, 10);
const png = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='.repeat(3);
const f = { code: s('JM-' + Math.random().toString(36).slice(2, 8).toUpperCase()), phone: s(phone), name: s(name), note: s(''), serviceId: s('cut'), serviceName: s('قص'), date: s(d), time: s('14:00'), price: s('750'), deposit: s('230'), pay: s(pay), txn: s(''), status: s(pay === 'sham' ? 'بانتظار التأكيد' : 'بانتظار الحضور'), reg: s('2026-11-27 12:00:00') };
f.code = s(String(f.code.stringValue).toUpperCase().replace(/[^A-Z0-9-]/g, 'X'));
const writes = [{ update: { name: `${P}/bookings/${phone}`, fields: f }, updateTransforms: [{ fieldPath: 'createdAt', setToServerValue: 'REQUEST_TIME' }] }];
if (pay === 'sham') writes.push({ update: { name: `${P}/receipts/${phone}`, fields: { code: f.code, mime: s('image/png'), data: s(png) } } });
const r = await fetch('http://127.0.0.1:8080/v1/' + P.replace('/documents', '') + '/documents:commit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ writes }) });
console.log(r.status, (await r.text()).slice(0, 200));
