import re

# ---- rules ----
r = open('../firebase/firestore.rules.tpl', encoding='utf8').read()
open('../firebase/firestore.rules.before-date2.tpl', 'w', encoding='utf8').write(r)
x = "'serviceId2', 'serviceName2', 'payChoice', 'payAmount'];"
assert x in r
r = r.replace(x, "'serviceId2', 'serviceName2', 'payChoice', 'payAmount', 'date2', 'time2'];", 1)
x = "        && d.time is string && d.time.matches('^[0-9]{2}:(00|30)$') && d.time >= '09:30' && d.time <= '19:30'\n"
assert x in r
r = r.replace(x, x + """        // موعد منفصل للخدمة الثانية (اختياري): يلزمه خدمة ثانية، وتاريخ لم يمضِ، وساعة ضمن الدوام
        && d.date2 is string && d.time2 is string
        && (d.date2 == ''
              ? d.time2 == ''
              : (d.serviceId2 != ''
                 && d.date2.matches('^20[0-9]{2}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])$') && d.date2 >= todayStr()
                 && d.time2.matches('^[0-9]{2}:(00|30)$') && d.time2 >= '09:30' && d.time2 <= '19:30'))
""", 1)
open('../firebase/firestore.rules.tpl', 'w', encoding='utf8').write(r)

# ---- rules tests ----
t = open('../firebase/tests/rules.test.mjs', encoding='utf8').read()
open('../firebase/tests/rules.test.before-date2.mjs', 'w', encoding='utf8').write(t)
x = "serviceId2: '', serviceName2: '',"
assert x in t
t = t.replace(x, "serviceId2: '', serviceName2: '', date2: '', time2: '',", 1)
extra = """  'date2 without a second service': () => book(anon(), booking({ date2: day(4), time2: '10:00' })),
  'time2 without date2': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', time2: '10:00' })),
  'date2 in the past': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: day(-2), time2: '10:00' })),
  'time2 outside working hours': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: day(4), time2: '21:00' })),
  'date2 malformed': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: '2026/12/09', time2: '10:00' })),
"""
t = t.replace("  'code malformed':", extra + "  'code malformed':", 1)
t = t.replace("await t('accepted: today as the date'", """await t('accepted: two services on two different days', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', date2: day(5), time2: '15:30', price: '2000 + 750' }))); })());
await t('accepted: today as the date'""", 1)
open('../firebase/tests/rules.test.mjs', 'w', encoding='utf8').write(t)

# ---- admin adapter ----
a = open('../firebase/admin-adapter.js', encoding='utf8').read()
x = "id: d.code, _doc: docId || d.code, phone: d.phone, name: d.name, note: d.note || '', date: d.date, time: d.time,"
assert x in a
a = a.replace(x, "id: d.code, _doc: docId || d.code, phone: d.phone, name: d.name, note: d.note || '', date: d.date, time: d.time, date2: d.date2 || '', time2: d.time2 || '', service1: d.serviceName, service2: d.serviceId2 ? d.serviceName2 : '',", 1)
open('../firebase/admin-adapter.js', 'w', encoding='utf8').write(a)

# ---- admin UI: show both appointments ----
m = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-date2.html', 'w', encoding='utf8').write(m)
x = "  d.appendChild(el('div','when',longDate(b.date)+' · '+t12(b.time)));"
assert x in m
m = m.replace(x, """  if(b.date2){d.appendChild(el('div','when','▪ '+b.service1+': '+longDate(b.date)+' · '+t12(b.time)));d.appendChild(el('div','when','▪ '+b.service2+': '+longDate(b.date2)+' · '+t12(b.time2)))}
  else d.appendChild(el('div','when',longDate(b.date)+' · '+t12(b.time)));""", 1)
x = "r.appendChild(el('td','',longDate(b.date)+' · '+t12(b.time)));"
assert x in m
m = m.replace(x, "r.appendChild(el('td','',longDate(b.date)+' · '+t12(b.time)+(b.date2?' / '+longDate(b.date2)+' · '+t12(b.time2):'')));", 1)
x = "'التاريخ','الوقت','السعر'"
assert x in m
m = m.replace(x, "'التاريخ','الوقت','التاريخ (الخدمة الثانية)','الوقت (الخدمة الثانية)','السعر'", 1)
x = "b.service,b.date,b.time,b.price,"
assert x in m
m = m.replace(x, "b.service,b.date,b.time,b.date2,b.time2,b.price,", 1)
open('Admin.src.html', 'w', encoding='utf8').write(m)
print('date2 ok')
