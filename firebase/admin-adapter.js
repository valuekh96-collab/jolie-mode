// محوّل لوحة الإدارة إلى Firebase: يحاكي دوال الخادم القديم (نفس الأسماء والأشكال) فتبقى الواجهة كما هي.
// يُجمَّع بـ esbuild إلى admin-fs.js. __FB_CONFIG__ يُحقن عند البناء.
import { initializeApp } from 'firebase/app';
import { getAuth, connectAuthEmulator, signInWithEmailAndPassword, signOut, onAuthStateChanged, updatePassword } from 'firebase/auth';
import {
  initializeFirestore, connectFirestoreEmulator, persistentLocalCache, persistentMultipleTabManager, doc, getDoc, setDoc, updateDoc, onSnapshot,
  collection, getDocs, FieldPath, deleteField, writeBatch, arrayUnion,
} from 'firebase/firestore';

const CFG = __FB_CONFIG__;
const app = initializeApp(CFG);
const auth = getAuth(app);
let db;
try { db = initializeFirestore(app, { localCache: persistentLocalCache({ tabManager: persistentMultipleTabManager() }) }); }
catch (e) { db = initializeFirestore(app, {}); }

if (CFG.emulator) { connectAuthEmulator(auth, 'http://127.0.0.1:9099', { disableWarnings: true }); connectFirestoreEmulator(db, '127.0.0.1', 8080); }

const DEF_WA = ['أهلاً {الاسم} 🤍', 'تم تأكيد حجزكِ في جولي مود.', 'الخدمة: {الخدمة}', 'الموعد: {التاريخ} الساعة {الوقت}', 'رقم الحجز: {الرقم}', 'بانتظاركِ!'].join('\n');
const DEF_REMIND = ['أهلاً {الاسم} 🤍', 'حجزكِ في جولي مود بانتظار التثبيت.', 'الخدمة: {الخدمة}', 'الموعد: {التاريخ} الساعة {الوقت}',
  'لتثبيت الحجز يرجى الحضور {المهلة}، وإلا سيُعتبر الحجز ملغياً.', 'رقم الحجز: {الرقم}'].join('\n');

const st = { cfg: null, priv: null, bookings: null, raw: null, sw: {}, unsubs: [], waiters: [], listening: false };
const listeners = new Set();

const stamp = (ms = Date.now()) => new Date(ms + 3 * 3600000).toISOString().slice(0, 16).replace('T', ' ');
const dmDate = (ms = Date.now()) => new Date(ms + 3 * 3600000).toISOString().slice(0, 10);
const toLocal = (ms) => (ms ? new Date(ms + 3 * 3600000).toISOString().slice(0, 16) : '');
const fromLocal = (s) => {
  const m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})$/);
  if (!m) throw new Error('اكتبي تاريخاً ووقتاً صحيحَين.');
  return Date.UTC(+m[1], +m[2] - 1, +m[3], +m[4], +m[5]) - 3 * 3600000;
};

function compactNames(a, b) {
  if (!b) return a;
  const x = a.split(' | '), y = b.split(' | ');
  return x.length > 1 && y.length > 1 && x[0] === y[0] ? x[0] + ' (' + x[1] + ' + ' + y[1] + ')' : a + ' + ' + b;
}
function item(d, docId) {
  return {
    id: d.code, _doc: docId || d.code, phone: d.phone, name: d.name, note: d.note || '', date: d.date, time: d.time, date2: d.date2 || '', time2: d.time2 || '', service1: d.serviceName, service2: d.serviceId2 ? d.serviceName2 : '',
    service: compactNames(d.serviceName, d.serviceId2 ? d.serviceName2 : ''), price: d.price,
    status: d.status, pay: d.pay === 'sham' ? 'شام كاش' : 'بالحضور', txn: d.txn || '', hasReceipt: d.pay === 'sham' || !!(st.sw && st.sw[d.code]), swReq: (d.pay !== 'sham' && st.sw && st.sw[d.code]) ? { payChoice: st.sw[d.code].payChoice, payAmount: st.sw[d.code].payAmount } : null, waSent: d.waSent || '',
    remindSent: d.remindSent || '', reg: d.reg || '', confirmedAt: d.confirmedAt || '', deposit: d.deposit || '',
    payChoice: d.payChoice || 'min', payAmount: d.payAmount || '', paidAmount: d.paidAmount || '', paidAt: d.paidAt || '', log: d.log || [],
  };
}
const ready = () => st.cfg !== null && st.bookings !== null && st.priv !== null;
function flush() { if (ready()) { st.waiters.splice(0).forEach((f) => f()); listeners.forEach((f) => { try { f(); } catch (e) { /* ignore */ } }); } }

function startListening() {
  if (st.listening) return;
  st.listening = true;
  const err = (e) => { console.warn('listen', e && e.code); };
  st.unsubs.push(onSnapshot(doc(db, 'config', 'public'), (s) => { st.cfg = s.exists() ? s.data() : {}; flush(); }, err));
  st.unsubs.push(onSnapshot(doc(db, 'config', 'private'), (s) => { st.priv = s.exists() ? s.data() : {}; flush(); }, err));
  st.unsubs.push(onSnapshot(collection(db, 'bookings'), (s) => { st.raw = s.docs; st.bookings = st.raw.map((d) => item(d.data(), d.id)); flush(); }, err));
  st.unsubs.push(onSnapshot(collection(db, 'switches'), (s) => { st.sw = {}; s.docs.forEach((d) => { st.sw[d.id] = d.data(); }); if (st.raw) { st.bookings = st.raw.map((d) => item(d.data(), d.id)); flush(); } }, err));
}
function stopListening() { st.unsubs.splice(0).forEach((u) => u()); st.cfg = st.priv = st.bookings = st.raw = null; st.sw = {}; st.listening = false; }
const whenReady = () => (ready() ? Promise.resolve() : new Promise((res) => { st.waiters.push(res); }));

function offerInfo() {
  const c = st.cfg || {}, from = c.offerFrom || 0, to = c.offerTo || 0, n = Date.now();
  const state = !from || !to ? 'off' : n < from ? 'scheduled' : n < to ? 'active' : 'ended';
  return { from: toLocal(from), to: toLocal(to), now: toLocal(n), state };
}
function settings() {
  const c = st.cfg || {}, p = c.pay || {}, v = st.priv || {};
  const u = String(p.qr || '').trim();
  const m = u.match(/drive\.google\.com\/file\/d\/([\w-]{10,})/) || u.match(/[?&]id=([\w-]{10,})/);
  const prev = m ? 'https://lh3.googleusercontent.com/d/' + m[1] : (/^https:\/\//.test(u) ? u : '');
  return { qr: u, shamName: p.shamName || '', shamAccount: p.shamAccount || '', cashFrom: p.cashFrom || '', cashTo: p.cashTo || '', cashNote: p.cashNote || '', depPct: p.depPct == null ? 30 : p.depPct,
    waMsg: v.waMsg || DEF_WA, remindMsg: v.remindMsg || DEF_REMIND, deadline: v.deadline || 'خلال يومي 8 و 9 كانون الأول',
    qrOk: !!prev, qrPreview: prev, sheetUrl: '' };
}
const find = (id) => (st.bookings || []).find((b) => b.id === String(id));
const need = (c, m) => { if (!c) throw new Error(m); };

async function migrateLegacy() {
  const old = (st.bookings || []).filter((b) => b._doc !== b.id);
  for (const b of old) {
    try {
      const src = await getDoc(doc(db, 'bookings', b._doc)); if (!src.exists()) continue;
      const batch = writeBatch(db), data = src.data();
      batch.set(doc(db, 'bookings', b.id), data);
      batch.delete(doc(db, 'bookings', b._doc));
      if (b.status !== 'ملغي') { const lk = await getDoc(doc(db, 'active', b.phone)); if (!lk.exists()) batch.set(doc(db, 'active', b.phone), { code: b.id }); }
      if (b.hasReceipt) { const r = await getDoc(doc(db, 'receipts', b._doc)); if (r.exists()) { batch.set(doc(db, 'receipts', b.id), r.data()); batch.delete(doc(db, 'receipts', b._doc)); } }
      await batch.commit();
    } catch (e) { console.warn('migrate', b._doc, e && e.code); }
  }
  return old.length;
}

const FN = {
  async adminLogin(email, pass) {
    try { await signInWithEmailAndPassword(auth, String(email || '').trim(), String(pass || '')); }
    catch (e) {
      const c = e && e.code || '';
      if (c === 'auth/too-many-requests') throw new Error('محاولات كثيرة خاطئة. انتظري قليلاً ثم حاولي مجدداً.');
      if (c === 'auth/network-request-failed') throw new Error('تعذّر الاتصال. تأكدي من الإنترنت وحاولي مجدداً.');
      throw new Error('البريد أو كلمة المرور غير صحيحة.');
    }
    startListening();
    return { token: 'fs', device: true };
  },
  async adminLogout() { stopListening(); await signOut(auth); return true; },
  async adminList() {
    startListening(); await whenReady();
    if (!st.migrated && st.bookings.some((b) => b._doc !== b.id)) { st.migrated = true; migrateLegacy(); }
    const rank = { 'بانتظار التأكيد': 0, 'بانتظار الحضور': 1, 'مثبّت': 2, 'ملغي': 3 };
    const items = st.bookings.slice().sort((a, b) => { const ra = rank[a.status] ?? 1, rb = rank[b.status] ?? 1; return ra !== rb ? ra - rb : ((a.date + a.time) < (b.date + b.time) ? -1 : 1); });
    const s = settings();
    return { items, waMsg: s.waMsg, remindMsg: s.remindMsg, deadline: s.deadline, today: dmDate(), now: stamp(), offer: offerInfo() };
  },
  async adminFeedback() {
    const snap = await getDocs(collection(db, 'feedback'));
    const items = snap.docs.map((d) => { const v = d.data(); const b = find(v.code); return { code: v.code, stars: v.stars, comment: v.comment || '', at: v.createdAt && v.createdAt.toMillis ? v.createdAt.toMillis() : 0, name: b ? b.name : '', service: b ? b.service : '' }; }).sort((p, q) => q.at - p.at);
    const n = items.length, avg = n ? items.reduce((s, i) => s + i.stars, 0) / n : 0;
    const dist = [0, 0, 0, 0, 0, 0]; items.forEach((i) => { dist[i.stars]++; });
    return { items, count: n, avg, dist };
  },
  async adminDeleteBookings(ids) {
    const list = (Array.isArray(ids) ? ids : [ids]).map((i) => find(i)).filter(Boolean);
    need(list.length, 'لا حجوزات للحذف.');
    need(list.every((b) => b.status === 'ملغي'), 'يمكن حذف الحجوزات الملغاة فقط. ألغي الحجز أولاً.');
    let n = 0;
    for (let i = 0; i < list.length; i += 100) {
      const batch = writeBatch(db);
      for (const b of list.slice(i, i + 100)) {
        batch.delete(doc(db, 'bookings', b._doc));
        batch.delete(doc(db, 'receipts', b._doc));
        batch.delete(doc(db, 'switches', b.id));
        const lk = await getDoc(doc(db, 'active', b.phone));
        if (lk.exists() && lk.data().code === b.id) batch.delete(doc(db, 'active', b.phone));
        n++;
      }
      await batch.commit();
    }
    return { ok: true, deleted: n };
  },
  async adminSwitchToSham(id) {
    const b = find(id); need(b && b.swReq, 'لا يوجد طلب تحويل لهذا الحجز.');
    const batch = writeBatch(db);
    batch.update(doc(db, 'bookings', b._doc), { pay: 'sham', payChoice: b.swReq.payChoice, payAmount: b.swReq.payAmount, status: 'بانتظار التأكيد', log: arrayUnion(stamp() + ' · حوّلت الزبونة الدفع إلى شام كاش (' + b.swReq.payAmount + ')') });
    batch.delete(doc(db, 'switches', b.id));
    await batch.commit(); return { ok: true };
  },
  async adminSetStatus(id, status, extra) {
    need(['مثبّت', 'ملغي', 'بانتظار التأكيد', 'بانتظار الحضور'].includes(status), 'حالة غير صالحة.');
    const b = find(id); need(b, 'لم يُعثر على الحجز.');
    const ref = doc(db, 'bookings', b._doc), lockRef = doc(db, 'active', b.phone);
    const patch = { status, confirmedAt: status === 'مثبّت' ? stamp() : '' };
    let note = status;
    if (extra && extra.paidAmount) {
      const v = String(extra.paidAmount).trim().slice(0, 40); need(v, 'اكتبي المبلغ المدفوع.');
      patch.paidAmount = v; patch.paidAt = stamp(); note += ' · مدفوع ' + v;
    }
    const reopening = status === 'بانتظار التأكيد' || status === 'بانتظار الحضور';
    if (reopening && b.paidAmount) { patch.paidAmount = deleteField(); patch.paidAt = deleteField(); note += ' · أُلغي تسجيل الدفعة'; }
    patch.log = arrayUnion(stamp() + ' · ' + note);
    const batch = writeBatch(db);
    batch.update(ref, patch);
    const lock = await getDoc(lockRef);
    if (status === 'ملغي') { if (lock.exists() && lock.data().code === b.id) batch.delete(lockRef); }
    else if (b.status === 'ملغي') {
      need(!lock.exists() || lock.data().code === b.id, 'لهذا الرقم حجز نشط آخر. ألغيه أولاً ثم أعيدي هذا الحجز.');
      if (!lock.exists()) batch.set(lockRef, { code: b.id });
    }
    await batch.commit();
    const out = Object.assign({}, b, { status, confirmedAt: patch.confirmedAt });
    if (patch.paidAmount && typeof patch.paidAmount === 'string') { out.paidAmount = patch.paidAmount; out.paidAt = patch.paidAt; } else if (reopening) { out.paidAmount = ''; out.paidAt = ''; }
    return out;
  },
  async adminSetPaid(id, amount) {
    const b = find(id); need(b, 'لم يُعثر على الحجز.');
    const v = String(amount || '').trim().slice(0, 40); need(v, 'اكتبي المبلغ المدفوع.');
    await updateDoc(doc(db, 'bookings', b._doc), { paidAmount: v, paidAt: stamp(), log: arrayUnion(stamp() + ' · تعديل المبلغ المدفوع إلى ' + v) });
    return Object.assign({}, b, { paidAmount: v, paidAt: stamp() });
  },
  async adminReceipt(id) {
    const b = find(id); need(b && b.hasReceipt, 'لا يوجد وصل لهذا الحجز.');
    const s = await getDoc(doc(db, 'receipts', b._doc)); need(s.exists(), 'تعذّر فتح الوصل.');
    const d = s.data(); return { mime: d.mime, data: d.data };
  },
  async adminMarkSent(id, kind) {
    const b = find(id); need(b, 'لم يُعثر على الحجز.');
    const patch = kind === 'remind' ? { remindSent: stamp() } : { waSent: stamp() };
    await updateDoc(doc(db, 'bookings', b._doc), patch);
    return Object.assign({}, b, patch);
  },
  async adminSetOffer(from, to) {
    const f = fromLocal(from), t = fromLocal(to);
    need(t > f, 'وقت النهاية يجب أن يكون بعد وقت البداية.');
    need(t - f <= 90 * 86400000, 'مدة العرض لا تزيد عن 90 يوماً.');
    need(t > Date.now(), 'وقت النهاية مضى. اختاري وقتاً قادماً.');
    await setDoc(doc(db, 'config', 'public'), { offerFrom: f, offerTo: t }, { merge: true });
    st.cfg = Object.assign({}, st.cfg, { offerFrom: f, offerTo: t });
    return offerInfo();
  },
  async adminClearOffer() {
    await setDoc(doc(db, 'config', 'public'), { offerFrom: 0, offerTo: 0 }, { merge: true });
    st.cfg = Object.assign({}, st.cfg, { offerFrom: 0, offerTo: 0 });
    return offerInfo();
  },
  async adminGetSettings() { startListening(); await whenReady(); return settings(); },
  async adminSetSettings(s) {
    s = s || {};
    const txt = (k, max) => String(s[k] == null ? '' : s[k]).trim().slice(0, max);
    const pay = {};
    if (s.qr != null) { const v = txt('qr', 500); need(v === '' || /^https:\/\//.test(v), 'رابط صورة QR غير صالح. استخدمي رابط Drive أو رابطاً يبدأ بـ https.'); pay.qr = v; }
    if (s.shamName != null) pay.shamName = txt('shamName', 80);
    if (s.shamAccount != null) pay.shamAccount = txt('shamAccount', 80);
    ['cashFrom', 'cashTo'].forEach((k) => { if (s[k] != null) { const v = txt(k, 10); need(v === '' || /^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(v), 'التاريخ غير صالح.'); pay[k] = v; } });
    need(!(pay.cashFrom && pay.cashTo && pay.cashFrom > pay.cashTo), 'آخر يوم يجب أن يكون بعد أول يوم.');
    if (s.cashNote != null) { const v = txt('cashNote', 400); if (v) { need(v.length >= 5, 'ملاحظة الدفع بالحضور قصيرة جداً.'); pay.cashNote = v; } }
    if (s.depPct != null && String(s.depPct).trim() !== '') { const n = Number(String(s.depPct).replace('%', '')); need(!isNaN(n) && n >= 1 && n <= 100, 'نسبة دفعة التثبيت بين 1 و100.'); pay.depPct = Math.round(n * 100) / 100; }
    const priv = {};
    if (s.waMsg != null) { const v = txt('waMsg', 1000); need(v.length >= 5, 'النص قصير جداً.'); priv.waMsg = v; }
    if (s.remindMsg != null) { const v = txt('remindMsg', 1000); need(v.length >= 5, 'النص قصير جداً.'); priv.remindMsg = v; }
    if (s.deadline != null) priv.deadline = txt('deadline', 120);
    if (Object.keys(pay).length) await setDoc(doc(db, 'config', 'public'), { pay }, { merge: true });
    if (Object.keys(priv).length) await setDoc(doc(db, 'config', 'private'), priv, { merge: true });
    if (s.pin != null && String(s.pin).trim() !== '') {
      const p = String(s.pin).trim(); need(p.length >= 8, 'كلمة المرور 8 أحرف على الأقل.');
      try { await updatePassword(auth.currentUser, p); } catch (e) { throw new Error(e && e.code === 'auth/requires-recent-login' ? 'سجّلي الدخول من جديد ثم غيّري كلمة المرور.' : 'تعذّر تغيير كلمة المرور.'); }
    }
    return settings();
  },
  // الخدمات: المصدر الآن هو config/public (لا الشيت)
  async adminServices() {
    startListening(); await whenReady();
    const sv = (st.cfg && st.cfg.services) || {};
    return Object.keys(sv).map((id) => Object.assign({ id }, sv[id])).sort((a, b) => (a.order || 0) - (b.order || 0));
  },
  async adminSaveService(s) {
    s = s || {};
    const id = String(s.id || ('s' + Date.now().toString(36)));
    need(/^[A-Za-z0-9_-]{1,40}$/.test(id), 'معرّف غير صالح.');
    const num = (v) => { const n = Number(v); return isNaN(n) || n < 0 ? 0 : n; };
    const name = String(s.name || '').trim(), cat = String(s.category || '').trim();
    need(name.length >= 2 && name.length <= 120, 'اكتبي اسم الخدمة.'); need(cat.length >= 2 && cat.length <= 40, 'اكتبي التصنيف.');
    const price = num(s.price); need(price > 0, 'اكتبي السعر.');
    const o = { name, category: cat, price, priceHi: num(s.priceHi), offer: num(s.offer), offerHi: num(s.offerHi), from: !!s.from, note: String(s.note || '').trim().slice(0, 200),
      deposit: num(s.deposit), depFull: !!s.depFull, cur: s.cur === '$' ? '$' : '', available: s.available !== false, order: num(s.order) || Date.now() % 100000 };
    await setDoc(doc(db, 'config', 'public'), { services: { [id]: o } }, { merge: true });
    return id;
  },
  async adminDeleteService(id) {
    await updateDoc(doc(db, 'config', 'public'), new FieldPath('services', String(id)), deleteField());
    return true;
  },
  async adminSeedNew(json) {
    need(json && json.services && Object.keys(json.services).length, 'ملف الخدمات فارغ.');
    const cur = await getDoc(doc(db, 'config', 'public'));
    const have = (cur.exists() && (cur.data() || {}).services) || {};
    const add = {}; Object.keys(json.services).forEach((id) => { if (!have[id]) add[id] = json.services[id]; });
    const n = Object.keys(add).length;
    if (n) await setDoc(doc(db, 'config', 'public'), { services: add }, { merge: true });
    return n;
  },
  async adminSeed(json) {
    need(json && json.services && Object.keys(json.services).length, 'ملف التهيئة فارغ.');
    const cur = await getDoc(doc(db, 'config', 'public'));
    need(!cur.exists() || !Object.keys((cur.data() || {}).services || {}).length, 'الخدمات موجودة مسبقاً.');
    const old = cur.exists() ? cur.data() : {};
    const j = Object.assign({}, json);
    if ((old.offerFrom || 0) > 0) { delete j.offerFrom; delete j.offerTo; }          // لا نمسح عرضاً ضُبط قبل الاستيراد
    if (old.pay) { const mp = Object.assign({}, j.pay); Object.keys(old.pay).forEach((k) => { if (old.pay[k] !== '' && old.pay[k] != null) mp[k] = old.pay[k]; }); j.pay = mp; }   // ولا نمسح إعدادات دفع حُفظت (الفارغة لا تغلب القائمة)
    await setDoc(doc(db, 'config', 'public'), j, { merge: true });
    return true;
  },
};

window.JM_ADM = {
  ready() { return new Promise((res) => { const un = onAuthStateChanged(auth, (u) => { un(); if (u) startListening(); res(!!u); }); }); },
  onChange(fn) { listeners.add(fn); },
  call(fn, args) {
    // الواجهة القديمة تمرّر الرمز أولاً في أغلب الدوال. نتجاوزه.
    const noTok = ['adminLogin', 'adminLogout'];
    const a = noTok.includes(fn) ? args : args.slice(1);
    if (!FN[fn]) return Promise.reject(new Error('طلب غير معروف.'));
    return Promise.resolve().then(() => FN[fn](...a)).catch((e) => { throw (e instanceof Error ? e : new Error('حدث خطأ')); });
  },
};
