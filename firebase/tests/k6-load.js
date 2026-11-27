// اختبارات الحمل على REST (محاكي Firestore بقواعد الأمان الحقيقية).
// الاستعمال: k6 run -e SCENARIO=browse -e VUS=100 tests/k6-load.js
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Counter } from 'k6/metrics';

const BASE = __ENV.BASE || 'http://127.0.0.1:8080';
const P = 'projects/demo-jolie/databases/(default)/documents';
const SCENARIO = __ENV.SCENARIO || 'browse';
const VUS = Number(__ENV.VUS || 50);
const RUN = __ENV.RUN || String(Date.now() % 100000);

const ok = new Counter('booking_ok');
const denied = new Counter('booking_denied');
const other = new Counter('booking_other');
const tBook = new Trend('booking_ms', true);

const JSONH = { headers: { 'Content-Type': 'application/json' } };
const s = (v) => ({ stringValue: String(v) });
const day = (n) => new Date(Date.now() + 3 * 3600000 + n * 86400000).toISOString().slice(0, 10);
const phone = (i) => '09' + String(10000000 + ((Number(RUN) * 997 + i * 7919) % 89999999)).slice(0, 8);
const IMG = (kb) => 'A'.repeat(kb * 1024);

function commit(ph, code, pay, receiptKb) {
  const f = { code: s(code), phone: s(ph), name: s('زبونة ' + code), note: s(''), serviceId: s('cut'), serviceName: s('قص'), serviceId2: s(''), serviceName2: s(''), date: s(day(3)), time: s('14:00'),
    price: s('750'), deposit: s('230'), pay: s(pay), payChoice: s('min'), payAmount: s(pay === 'sham' ? '230' : ''), txn: s(''), status: s(pay === 'sham' ? 'بانتظار التأكيد' : 'بانتظار الحضور'), reg: s('2026-11-27 12:00:00') };
  const writes = [{ update: { name: `${P}/bookings/${code}`, fields: f }, updateTransforms: [{ fieldPath: 'createdAt', setToServerValue: 'REQUEST_TIME' }] },
    { update: { name: `${P}/active/${ph}`, fields: { code: s(code) } } }];
  if (pay === 'sham') writes.push({ update: { name: `${P}/receipts/${code}`, fields: { code: s(code), mime: s('image/jpeg'), data: s(IMG(receiptKb)) } } });
  return http.post(`${BASE}/v1/${P.replace('/documents', '')}/documents:commit`, JSON.stringify({ writes }), JSONH);
}
const codeFor = (i) => 'JM-' + (RUN + String(i)).replace(/[^0-9]/g, '').slice(-6).padStart(6, '0');

const scenarios = {
  browse: { executor: 'constant-vus', vus: VUS, duration: __ENV.DUR || '30s' },
  book: { executor: 'per-vu-iterations', vus: VUS, iterations: 1, maxDuration: '120s' },
  dupclick: { executor: 'per-vu-iterations', vus: VUS, iterations: 1, maxDuration: '120s' },
  receipts: { executor: 'per-vu-iterations', vus: VUS, iterations: 1, maxDuration: '180s' },
  security: { executor: 'per-vu-iterations', vus: 1, iterations: 1, maxDuration: '60s' },
};
export const options = { scenarios: { main: scenarios[SCENARIO] }, summaryTrendStats: ['avg', 'med', 'p(90)', 'p(95)', 'p(99)', 'max'] };

export default function () {
  const i = __VU;
  if (SCENARIO === 'browse') {
    const r = http.post(`${BASE}/v1/${P.replace('/documents', '')}/documents:batchGet`, JSON.stringify({ documents: [`${P}/config/public`] }), JSONH);
    check(r, { 'config 200': (x) => x.status === 200, 'has services': (x) => x.body.indexOf('services') > 0 });
    sleep(Math.random() * 2 + 1);
    return;
  }
  if (SCENARIO === 'book') {
    const r = commit(phone(i), codeFor(i), 'cash', 0);
    tBook.add(r.timings.duration);
    if (r.status === 200) ok.add(1); else if (r.status === 403) denied.add(1); else other.add(1);
    return;
  }
  if (SCENARIO === 'dupclick') {
    // الجميع يضغطون «تأكيد» لنفس الرقم في اللحظة نفسها بأكواد مختلفة: يجب أن ينجح واحد فقط
    const r = commit('0911000000', codeFor(i), 'cash', 0);
    tBook.add(r.timings.duration);
    if (r.status === 200) ok.add(1); else if (r.status === 403) denied.add(1); else other.add(1);
    return;
  }
  if (SCENARIO === 'receipts') {
    const r = commit(phone(i), codeFor(i), 'sham', Number(__ENV.KB || 150));
    tBook.add(r.timings.duration);
    if (r.status === 200) ok.add(1); else if (r.status === 403) denied.add(1); else other.add(1);
    return;
  }
  if (SCENARIO === 'security') {
    const doc = (p) => `${BASE}/v1/${P}/${p}`;
    commit('0922000001', 'JM-SEC001', 'sham', 5);
    const res = {
      'read booking': http.get(doc('bookings/JM-SEC001')).status,
      'read phone lock': http.get(doc('active/0922000001')).status,
      'delete phone lock': http.del(doc('active/0922000001')).status,
      'list bookings': http.get(doc('bookings')).status,
      'read receipt': http.get(doc('receipts/JM-SEC001')).status,
      'list receipts': http.get(doc('receipts')).status,
      'read private config': http.get(doc('config/private')).status,
      'list config': http.get(doc('config')).status,
      'patch booking status': http.patch(doc('bookings/JM-SEC001?updateMask.fieldPaths=status'), JSON.stringify({ fields: { status: s('مثبّت') } }), JSONH).status,
      'delete booking': http.del(doc('bookings/JM-SEC001')).status,
      'delete receipt': http.del(doc('receipts/JM-SEC001')).status,
      'write public config': http.patch(doc('config/public?updateMask.fieldPaths=offerFrom'), JSON.stringify({ fields: { offerFrom: { integerValue: '1' } } }), JSONH).status,
      'forged admin token': http.get(doc('bookings/JM-SEC001'), { headers: { Authorization: 'Bearer eyJhbGciOiJub25lIn0.eyJlbWFpbCI6ImFkbWluQHRlc3QubG9jYWwifQ.' } }).status,
    };
    for (const [k, v] of Object.entries(res)) console.log(`SEC ${k}: ${v}`);
    check(res, Object.fromEntries(Object.keys(res).map((k) => [k + ' denied', (r) => r[k] === 403 || r[k] === 401])));
  }
}
