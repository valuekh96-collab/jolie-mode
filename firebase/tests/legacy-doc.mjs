// يضع حجزاً بالمخطط القديم (المستند باسم الهاتف) عبر REST بصلاحية المالك، لاختبار الترحيل.
const P = 'projects/demo-jolie/databases/(default)/documents', s = (v) => ({ stringValue: v });
const d = new Date(Date.now() + 3 * 3600000 + 2 * 86400000).toISOString().slice(0, 10);
const f = { code: s('JM-LEGACY'), phone: s('0944000777'), name: s('زبونة قديمة'), note: s(''), serviceId: s('cut'), serviceName: s('قص'), date: s(d), time: s('10:00'), price: s('750'), deposit: s('230'), pay: s('cash'), txn: s(''), status: s('بانتظار الحضور'), reg: s('2026-11-27 09:00:00'), serviceId2: s(''), serviceName2: s(''), payChoice: s('min'), payAmount: s('') };
const r = await fetch(`http://127.0.0.1:8080/v1/${P}/bookings/0944000777`, { method: 'PATCH', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer owner' }, body: JSON.stringify({ fields: f }) });
console.log('legacy doc', r.status);
