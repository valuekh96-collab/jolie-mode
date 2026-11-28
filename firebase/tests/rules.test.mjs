// اختبارات قواعد الأمان على محاكي Firestore. تشغيل: npm run test:rules (داخل emulators:exec)
import fs from 'node:fs';
import { initializeTestEnvironment, assertFails, assertSucceeds } from '@firebase/rules-unit-testing';
import { doc, getDoc, setDoc, updateDoc, deleteDoc, writeBatch, serverTimestamp, collection, getDocs } from 'firebase/firestore';

const env = await initializeTestEnvironment({
  projectId: 'demo-jolie',
  firestore: { rules: fs.readFileSync('firestore.rules', 'utf8'), host: '127.0.0.1', port: 8080 },
});

let pass = 0, fail = 0;
const t = async (name, p) => { try { await p; pass++; console.log('PASS', name); } catch (e) { fail++; console.log('FAIL', name, '-', String(e.message).split('\n')[0].slice(0, 160)); } };

const dm = new Date(Date.now() + 3 * 3600000);
const ymd = (d) => d.toISOString().slice(0, 10);
const day = (n) => ymd(new Date(dm.getTime() + n * 86400000));
const IMG = 'A'.repeat(2000);

const cfg = (over = {}) => ({
  services: {
    hydra: { name: 'جلسة تنظيف بشرة هايدرافيشل', category: 'البشرة', price: 2500, offer: 2000, available: true, order: 1 },
    cut: { name: 'قص', category: 'الشعر', price: 750, available: true, order: 2 },
    hidden: { name: 'مخفية', category: 'الشعر', price: 1, available: false, order: 3 },
  },
  offerFrom: Date.now() - 3600000, offerTo: Date.now() + 3600000,
  pay: { qr: '', shamName: '', cashNote: 'x', depPct: 30 },
  ...over,
});

async function reset(over) {
  await env.clearFirestore();
  await env.withSecurityRulesDisabled(async (c) => {
    const db = c.firestore();
    await setDoc(doc(db, 'config/public'), cfg(over));
    await setDoc(doc(db, 'config/private'), { waMsg: 'secret template' });
  });
}

const anon = () => env.unauthenticatedContext().firestore();
const adminDb = () => env.authenticatedContext('adm', { email: 'admin@test.local' }).firestore();
const userDb = () => env.authenticatedContext('u1', { email: 'someone@else.com' }).firestore();

const booking = (over = {}) => ({
  code: 'JM-ABC123', phone: '0933111222', name: 'سارة', note: '', serviceId: 'hydra', serviceName: 'جلسة تنظيف بشرة هايدرافيشل', serviceId2: '', serviceName2: '', date2: '', time2: '',
  date: day(3), time: '11:00', price: '2000', deposit: '600', pay: 'cash', payChoice: 'min', payAmount: '', txn: '', status: 'بانتظار الحضور',
  createdAt: serverTimestamp(), reg: '2026-11-27 10:00:00', ...over,
});
const receipt = (over = {}) => ({ code: 'JM-ABC123', mime: 'image/jpeg', data: IMG, ...over });

async function book(db, b, r, opt = {}) {
  const batch = writeBatch(db);
  batch.set(doc(db, 'bookings', b.code), b);
  if (!opt.noLock) batch.set(doc(db, 'active', b.phone), { code: b.code });
  if (r) batch.set(doc(db, 'receipts', b.code), r);
  return batch.commit();
}
const sham = (over = {}) => booking({ pay: 'sham', status: 'بانتظار التأكيد', txn: '884211', payChoice: 'min', payAmount: '600', ...over });

await reset();
await t('cash booking is accepted', assertSucceeds(book(anon(), booking())));
await reset();
await t('sham booking with its receipt is accepted', assertSucceeds(book(anon(), sham(), receipt())));
await reset();
await t('sham booking without a receipt is refused', assertFails(book(anon(), sham())));
await t('cash booking with a receipt is refused', assertFails(book(anon(), booking({ phone: '0933111223' }), receipt())));
await t('receipt with a different code is refused', assertFails(book(anon(), sham({ phone: '0933111224' }), receipt({ code: 'JM-ZZZ999' }))));
await t('receipt alone (no booking) is refused', assertFails(setDoc(doc(anon(), 'receipts', 'JM-RCP001'), receipt({ code: 'JM-RCP001' }))));
await t('oversized receipt refused', assertFails(book(anon(), sham({ phone: '0933111226' }), receipt({ data: 'A'.repeat(460000) }))));
await t('bad receipt mime refused', assertFails(book(anon(), sham({ phone: '0933111227' }), receipt({ mime: 'text/html' }))));

await reset();
await book(anon(), booking());
await t('public cannot read a booking', assertFails(getDoc(doc(anon(), 'bookings', 'JM-ABC123'))));
await t('public cannot list bookings', assertFails(getDocs(collection(anon(), 'bookings'))));
await t('public cannot read receipts', assertFails(getDoc(doc(anon(), 'receipts', 'JM-ABC123'))));
await t('public can read the public config', assertSucceeds(getDoc(doc(anon(), 'config/public'))));
await t('public cannot read the private config', assertFails(getDoc(doc(anon(), 'config/private'))));
await t('public cannot update a booking', assertFails(updateDoc(doc(anon(), 'bookings', 'JM-ABC123'), { status: 'مثبّت' })));
await t('public cannot delete a booking', assertFails(deleteDoc(doc(anon(), 'bookings', 'JM-ABC123'))));
await t('public cannot write config', assertFails(updateDoc(doc(anon(), 'config/public'), { offerFrom: 1 })));
await t('a signed-in stranger is not the admin', assertFails(getDoc(doc(userDb(), 'bookings', 'JM-ABC123'))));
await t('a second booking for the same phone is refused', assertFails(book(anon(), booking({ code: 'JM-DDD444' }))));
await t('the lock cannot be read, changed or deleted by the public', Promise.all([assertFails(getDoc(doc(anon(), 'active', '0933111222'))), assertFails(updateDoc(doc(anon(), 'active', '0933111222'), { code: 'JM-ZZZ999' })), assertFails(deleteDoc(doc(anon(), 'active', '0933111222')))]));
await t('a lock cannot be created alone', assertFails(setDoc(doc(anon(), 'active', '0933111999'), { code: 'JM-NOBOOK' })));
await t('a booking without its phone lock is refused', assertFails(book(anon(), booking({ code: 'JM-NOLOCK', phone: '0933111888' }), null, { noLock: true })));
await t('admin can read a booking', assertSucceeds(getDoc(doc(adminDb(), 'bookings', 'JM-ABC123'))));
await t('a second listed admin email can also manage', assertSucceeds(getDoc(doc(env.authenticatedContext('adm2',{email:'second@test.local'}).firestore(),'bookings','JM-ABC123'))));
await t('admin can list bookings', assertSucceeds(getDocs(collection(adminDb(), 'bookings'))));
await t('admin can confirm a booking', assertSucceeds(updateDoc(doc(adminDb(), 'bookings', 'JM-ABC123'), { status: 'مثبّت', confirmedAt: '2026-11-27 11:00' })));
await t('admin can read the private config', assertSucceeds(getDoc(doc(adminDb(), 'config/private'))));
await t('admin can edit the public config', assertSucceeds(updateDoc(doc(adminDb(), 'config/public'), { offerTo: Date.now() + 1000 })));

// إلغاء ثم حجز جديد بالرقم نفسه: السجل القديم يبقى كاملاً
await reset();
await book(anon(), booking());
const RB = anon();
const rebook = (over = {}) => { const b = writeBatch(RB); b.set(doc(RB, 'bookings', 'JM-NEW111'), booking({ code: 'JM-NEW111', name: 'جديدة', ...over })); b.set(doc(RB, 'active', '0933111222'), { code: 'JM-NEW111' }); return b.commit(); };
await t('a new booking while the first is active is refused', assertFails(rebook()));
{ const adb = adminDb(); const b = writeBatch(adb); b.update(doc(adb, 'bookings', 'JM-ABC123'), { status: 'ملغي' }); b.delete(doc(adb, 'active', '0933111222')); await b.commit(); }
await t('after the admin cancels (lock removed) the same phone can book again', assertSucceeds(rebook()));
await t('the cancelled booking is still there (history is kept)', (async () => { const s = await getDoc(doc(adminDb(), 'bookings', 'JM-ABC123')); if (!s.exists() || s.data().status !== 'ملغي' || s.data().name !== 'سارة') throw new Error('history lost'); })());
await t('and both bookings are listed for the admin', (async () => { const s = await getDocs(collection(adminDb(), 'bookings')); if (s.size !== 2) throw new Error('count ' + s.size); })());
await t('the customer cannot overwrite an old booking', assertFails(setDoc(doc(anon(), 'bookings', 'JM-ABC123'), booking({ name: 'كتابة فوق السجل' }))));
await t('the customer still cannot flip a booking to confirmed', assertFails(updateDoc(doc(RB, 'bookings', 'JM-NEW111'), { status: 'مثبّت' })));

// التحقق من الحقول
await reset();
const bad = {
  'code not matching the document id': async () => { const db = anon(); const b = writeBatch(db); b.set(doc(db, 'bookings', 'JM-OTHER1'), booking()); b.set(doc(db, 'active', '0933111222'), { code: 'JM-ABC123' }); return b.commit(); },
  'lock pointing to another code': async () => { const db = anon(); const b = writeBatch(db); b.set(doc(db, 'bookings', 'JM-ABC123'), booking()); b.set(doc(db, 'active', '0933111222'), { code: 'JM-XXXXXX' }); return b.commit(); },
  'invalid phone format': () => book(anon(), booking({ phone: '0833111222' })),
  'name too short': () => book(anon(), booking({ name: 'ا' })),
  'name too long': () => book(anon(), booking({ name: 'ا'.repeat(81) })),
  'note too long': () => book(anon(), booking({ note: 'x'.repeat(401) })),
  'unknown service': () => book(anon(), booking({ serviceId: 'nope', serviceName: 'x' })),
  'unavailable service': () => book(anon(), booking({ serviceId: 'hidden', serviceName: 'مخفية' })),
  'service name mismatch': () => book(anon(), booking({ serviceName: 'اسم آخر' })),
  'pay value invalid': () => book(anon(), booking({ pay: 'bitcoin' })),
  'status does not match pay (cash but confirmed)': () => book(anon(), booking({ status: 'مثبّت' })),
  'status sham for cash': () => book(anon(), booking({ status: 'بانتظار التأكيد' })),
  'time before opening': () => book(anon(), booking({ time: '09:00' })),
  'time after closing': () => book(anon(), booking({ time: '20:00' })),
  'time minutes out of range': () => book(anon(), booking({ time: '10:75' })),
  'date in the past': () => book(anon(), booking({ date: day(-1) })),
  'date malformed': () => book(anon(), booking({ date: '2026/12/01' })),
  'date impossible month': () => book(anon(), booking({ date: '2026-13-01' })),
  'client-chosen createdAt': () => book(anon(), booking({ createdAt: new Date('2020-01-01') })),
  'extra field smuggled in (waSent)': () => book(anon(), booking({ waSent: 'x' })),
  'extra field smuggled in (confirmedAt)': () => book(anon(), booking({ confirmedAt: 'x' })),
  'missing required field': () => { const b = booking(); delete b.txn; return book(anon(), b); },
  'price not a string': () => book(anon(), booking({ price: 2000 })),
  'price too long': () => book(anon(), booking({ price: 'x'.repeat(81) })),
  'second service same as the first': () => book(anon(), booking({ serviceId2: 'hydra', serviceName2: 'جلسة تنظيف بشرة هايدرافيشل' })),
  'second service unknown': () => book(anon(), booking({ serviceId2: 'nope', serviceName2: 'x' })),
  'second service unavailable': () => book(anon(), booking({ serviceId2: 'hidden', serviceName2: 'مخفية' })),
  'second service name mismatch': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'غير القص' })),
  'second name without second id': () => book(anon(), booking({ serviceId2: '', serviceName2: 'قص' })),
  'second id without second name': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: '' })),
  'cash with a pay amount': () => book(anon(), booking({ payAmount: '600' })),
  'cash with choice full': () => book(anon(), booking({ payChoice: 'full', payAmount: '2000' })),
  'sham min with the wrong amount': () => book(anon(), sham({ payAmount: '100' }), receipt()),
  'sham full with the wrong amount': () => book(anon(), sham({ payChoice: 'full', payAmount: '1999' }), receipt()),
  'invalid pay choice': () => book(anon(), sham({ payChoice: 'half' }), receipt()),
  'sham with an empty pay amount': () => book(anon(), sham({ payChoice: 'custom', payAmount: '' }), receipt()),
  'date2 without a second service': () => book(anon(), booking({ date2: day(4), time2: '10:00' })),
  'time2 without date2': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', time2: '10:00' })),
  'date2 in the past': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: day(-2), time2: '10:00' })),
  'time2 outside working hours': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: day(4), time2: '21:00' })),
  'date2 malformed': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: '2026/12/09', time2: '10:00' })),
  'code malformed': () => book(anon(), booking({ code: 'hello' })),
};
for (const [name, fn] of Object.entries(bad)) { await reset(); await t('refused: ' + name, assertFails(fn())); }

await t('accepted: two different services in one booking', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', price: '2000 ل.س + 30$', deposit: '600' }))); })());
await t('accepted: sham paying the full amount', (async () => { await reset(); await assertSucceeds(book(anon(), sham({ payChoice: 'full', payAmount: '2000' }), receipt())); })());
await t('accepted: sham paying a custom amount above the deposit', (async () => { await reset(); await assertSucceeds(book(anon(), sham({ payChoice: 'custom', payAmount: '1200' }), receipt())); })());
await t('accepted: two services on two different days', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: day(5), time2: '15:30', price: '2000 + 750' }))); })());
const payOver = (o) => ({ pay: { qr: '', shamName: '', cashNote: 'x', depPct: 30, ...o } });
await t('cash before the first in-salon day is refused', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertFails(book(anon(), booking({ date: day(3) }))); })());
await t('cash on the first in-salon day is accepted', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertSucceeds(book(anon(), booking({ date: day(5) }))); })());
await t('the second appointment must not precede it either', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertFails(book(anon(), booking({ date: day(5), serviceId2: 'cut', serviceName2: 'قص', date2: day(4), time2: '10:00' }))); })());
await t('shamcash is allowed before that day', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertSucceeds(book(anon(), sham({ date: day(3) }), receipt())); })());
await t('cash after the in-salon days ended is refused', (async () => { await reset(payOver({ cashFrom: day(-3), cashTo: day(-1) })); await assertFails(book(anon(), booking({ date: day(3) }))); })());
await t('shamcash still works after those days', (async () => { await reset(payOver({ cashFrom: day(-3), cashTo: day(-1) })); await assertSucceeds(book(anon(), sham({ date: day(3) }), receipt())); })());
await t('no window configured: cash is unrestricted', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ date: day(1) }))); })());
await t('accepted: today as the date', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ date: day(0), time: '19:30' }))); })());
await t('accepted: flexible time 15:15', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ time: '15:15' }))); })());
await t('accepted: first slot 09:30', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ time: '09:30' }))); })());

// الحجز مغلق قبل العرض
await t('closed: no offer set (offerFrom 0)', (async () => { await reset({ offerFrom: 0, offerTo: 0 }); await assertFails(book(anon(), booking())); })());
await t('closed: offer scheduled in the future', (async () => { await reset({ offerFrom: Date.now() + 3600000, offerTo: Date.now() + 7200000 }); await assertFails(book(anon(), booking())); })());
await t('open: offer ended but was started', (async () => { await reset({ offerFrom: Date.now() - 7200000, offerTo: Date.now() - 3600000 }); await assertSucceeds(book(anon(), booking())); })());


// ---- تحويل حجز «بالحضور» إلى شام كاش ----
const swBatch = (db, id, over = {}, r = receipt({ code: id })) => { const b = writeBatch(db); b.set(doc(db, 'switches', id), { code: id, payChoice: 'min', payAmount: '600', ...over }); if (r) b.set(doc(db, 'receipts', id), r); return b.commit(); };
const seedCash = async (over = {}) => { await reset(); await env.withSecurityRulesDisabled(async (c) => { await setDoc(doc(c.firestore(), 'bookings/JM-ABC123'), { ...booking(over), createdAt: new Date() }); }); };
await seedCash(); await t('switch: cash booking can switch to sham with receipt', assertSucceeds(swBatch(anon(), 'JM-ABC123')));
await seedCash(); await t('switch: refused without receipt', assertFails(swBatch(anon(), 'JM-ABC123', {}, null)));
await seedCash(); await t('switch: refused with bad payChoice', assertFails(swBatch(anon(), 'JM-ABC123', { payChoice: 'x' })));
await seedCash(); await t('switch: refused with extra field', assertFails(swBatch(anon(), 'JM-ABC123', { evil: 1 })));
await seedCash({ pay: 'sham', status: 'بانتظار التأكيد', payAmount: '600' }); await t('switch: refused when booking already sham', assertFails(swBatch(anon(), 'JM-ABC123')));
await seedCash({ status: 'مؤكد' }); await t('switch: refused when booking not awaiting attendance', assertFails(swBatch(anon(), 'JM-ABC123')));
await reset(); await t('switch: refused for a booking that does not exist', assertFails(swBatch(anon(), 'JM-ABC123')));
await seedCash(); await t('receipt alone (no switch) on cash booking refused', assertFails(setDoc(doc(anon(), 'receipts', 'JM-ABC123'), receipt())));
await seedCash(); await assertSucceeds(swBatch(anon(), 'JM-ABC123')); await t('switch: cannot be repeated', assertFails(swBatch(anon(), 'JM-ABC123')));
await seedCash(); await t('switches: public cannot read', assertFails(getDoc(doc(anon(), 'switches', 'JM-ABC123'))));


// ---- تقييم التجربة ----
const fb = (db, id = 'JM-ABC123', over = {}) => setDoc(doc(db, 'feedback', id), { code: id, stars: 5, comment: 'جميل', createdAt: serverTimestamp(), ...over });
await seedCash(); await t('feedback: customer can rate an existing booking', assertSucceeds(fb(anon())));
await seedCash(); await t('feedback: stars 0 refused', assertFails(fb(anon(), 'JM-ABC123', { stars: 0 })));
await seedCash(); await t('feedback: stars 6 refused', assertFails(fb(anon(), 'JM-ABC123', { stars: 6 })));
await seedCash(); await t('feedback: stars as string refused', assertFails(fb(anon(), 'JM-ABC123', { stars: '5' })));
await seedCash(); await t('feedback: comment too long refused', assertFails(fb(anon(), 'JM-ABC123', { comment: 'x'.repeat(401) })));
await seedCash(); await t('feedback: extra field refused', assertFails(fb(anon(), 'JM-ABC123', { evil: 1 })));
await seedCash(); await t('feedback: code mismatch refused', assertFails(fb(anon(), 'JM-ABC123', { code: 'JM-ZZZZZZ' })));
await reset(); await t('feedback: no booking refused', assertFails(fb(anon())));
await seedCash(); await assertSucceeds(fb(anon())); await t('feedback: cannot be rewritten', assertFails(fb(anon(), 'JM-ABC123', { stars: 1 })));
await seedCash(); await assertSucceeds(fb(anon())); await t('feedback: public cannot read', assertFails(getDoc(doc(anon(), 'feedback', 'JM-ABC123'))));
await seedCash(); await assertSucceeds(fb(anon())); await t('feedback: admin can read', assertSucceeds(getDoc(doc(adminDb(), 'feedback', 'JM-ABC123'))));


await env.cleanup();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
