p = 'admin-adapter.js'
s = open(p, encoding='utf8').read()
open('admin-adapter.before-history.js', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)


rep("  collection, FieldPath, deleteField,\n} from 'firebase/firestore';", "  collection, FieldPath, deleteField, writeBatch, arrayUnion,\n} from 'firebase/firestore';")

# items carry the payment record + audit log, and remember their real document id
i = s.index("function item(d) {")
j = s.index("const ready = ")
s = s[:i] + r"""function item(d, docId) {
  return {
    id: d.code, _doc: docId || d.code, phone: d.phone, name: d.name, note: d.note || '', date: d.date, time: d.time,
    service: d.serviceName + (d.serviceId2 ? ' + ' + d.serviceName2 : ''), price: d.price,
    status: d.status, pay: d.pay === 'sham' ? 'شام كاش' : 'بالحضور', txn: d.txn || '', hasReceipt: d.pay === 'sham', waSent: d.waSent || '',
    remindSent: d.remindSent || '', reg: d.reg || '', confirmedAt: d.confirmedAt || '', deposit: d.deposit || '',
    payChoice: d.payChoice || 'min', payAmount: d.payAmount || '', paidAmount: d.paidAmount || '', paidAt: d.paidAt || '', log: d.log || [],
  };
}
""" + s[j:]
rep("st.bookings = s.docs.map((d) => item(d.data()));", "st.bookings = s.docs.map((d) => item(d.data(), d.id));")

# status changes never overwrite or delete a booking: only its phone lock moves
i = s.index("  async adminSetStatus(id, status) {")
j = s.index("  async adminReceipt(id) {")
s = s[:i] + r"""  async adminSetStatus(id, status, extra) {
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
""" + s[j:]
rep("    const s = await getDoc(doc(db, 'receipts', b._doc)); need(s.exists(), 'تعذّر فتح الوصل.');", "    const s = await getDoc(doc(db, 'receipts', b._doc)); need(s.exists(), 'تعذّر فتح الوصل.');")

# one-time migration of old phone-keyed documents (test data from the first beta)
rep("const FN = {", r"""async function migrateLegacy() {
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

const FN = {""")
rep("    startListening();\n    return { token: 'fs', device: true };", "    startListening();\n    return { token: 'fs', device: true };")
rep("    const rank = { 'بانتظار التأكيد': 0,", "    if (!st.migrated && st.bookings.some((b) => b._doc !== b.id)) { st.migrated = true; migrateLegacy(); }\n    const rank = { 'بانتظار التأكيد': 0,")
open(p, 'w', encoding='utf8').write(s)
print('adapter ok')
