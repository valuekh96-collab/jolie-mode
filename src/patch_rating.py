import re


def rd(p):
    return open(p, encoding='utf8', newline='').read()


def wr(p, s):
    open(p, 'w', encoding='utf8', newline='').write(s)


# ---------------- rules ----------------
r = rd('../firebase/firestore.rules.tpl')
SKIP1 = 'validFeedback' in r
if not SKIP1: wr('../firebase/firestore.rules.before-rating.tpl', r)
a = "    function validReceipt(id) {"
assert SKIP1 or a in r
if not SKIP1: r = r.replace(a, """    // تقييم تجربة الحجز: مرة واحدة لكل حجز حقيقي، نجوم 1-5 وملاحظة اختيارية
    function validFeedback(id) {
      let d = request.resource.data;
      return d.keys().hasOnly(['code', 'stars', 'comment', 'createdAt'])
        && id.matches('^JM-[A-Z0-9]{6}$')
        && d.code == id
        && d.stars is int && d.stars >= 1 && d.stars <= 5
        && d.comment is string && d.comment.size() <= 400
        && d.createdAt == request.time
        && exists(/databases/$(database)/documents/bookings/$(id));
    }

""" + a, 1)
b = "    match /switches/{id} {"
assert SKIP1 or b in r
if not SKIP1: r = r.replace(b, """    match /feedback/{id} {
      allow read, update, delete: if isAdmin();
      allow create: if isAdmin() || validFeedback(id);
    }

""" + b, 1)
if not SKIP1: wr('../firebase/firestore.rules.tpl', r)

# ---------------- rules tests ----------------
t = rd('../firebase/tests/rules.test.mjs')
SKIP2 = 'تقييم التجربة' in t
if not SKIP2: wr('../firebase/tests/rules.test.before-rating.mjs', t)
add = """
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
"""
i = t.rindex("await env.cleanup")
wr('../firebase/tests/rules.test.mjs', t[:i] + add + "\n" + t[i:])

# ---------------- admin adapter ----------------
a_ = rd('../firebase/admin-adapter.js')
SKIP3 = 'adminFeedback' in a_
if not SKIP3: wr('../firebase/admin-adapter.before-rating.js', a_)
x = "  async adminDeleteBookings(ids) {"
assert SKIP3 or x in a_
if not SKIP3: a_ = a_.replace(x, """  async adminFeedback() {
    const snap = await getDocs(collection(db, 'feedback'));
    const items = snap.docs.map((d) => { const v = d.data(); const b = find(v.code); return { code: v.code, stars: v.stars, comment: v.comment || '', at: v.createdAt && v.createdAt.toMillis ? v.createdAt.toMillis() : 0, name: b ? b.name : '', service: b ? b.service : '' }; }).sort((p, q) => q.at - p.at);
    const n = items.length, avg = n ? items.reduce((s, i) => s + i.stars, 0) / n : 0;
    const dist = [0, 0, 0, 0, 0, 0]; items.forEach((i) => { dist[i.stars]++; });
    return { items, count: n, avg, dist };
  },
""" + x, 1)
if not SKIP3:
    a_ = a_.replace("collection, FieldPath,", "collection, getDocs, FieldPath,", 1)
    wr('../firebase/admin-adapter.js', a_)

# ---------------- admin UI ----------------
m = rd('Admin.src.html')
wr('Admin.src.before-rating.html', m)
z = "function drawRecords(c){"
assert z in m
m = m.replace(z, """function drawFeedback(c){
  var box=el('div','fbox');box.appendChild(el('h4','','⭐ تقييمات التجربة'));var body=el('div','fbody','جارٍ التحميل…');box.appendChild(body);c.appendChild(box);
  call('adminFeedback',A.token).then(function(r){
    body.innerHTML='';
    if(!r.count){body.textContent='لا تقييمات بعد. تظهر هنا بعد أن تقيّم الزبونات تجربتهن.';return}
    var top=el('div','fsum');var big=el('b','',r.avg.toFixed(1));top.appendChild(big);var st=el('span','fstars','★★★★★');st.style.setProperty('--p',(r.avg/5*100)+'%');top.appendChild(st);top.appendChild(el('small','',r.count+' تقييم'));body.appendChild(top);
    for(var s=5;s>=1;s--){var row=el('div','fdist');row.appendChild(el('span','',s+' ★'));var bar=el('div','fbar');var fill=el('i');fill.style.width=(r.dist[s]/r.count*100)+'%';bar.appendChild(fill);row.appendChild(bar);row.appendChild(el('span','',String(r.dist[s])));body.appendChild(row)}
    r.items.slice(0,30).forEach(function(i){var it=el('div','fitem');var h=el('div','fh');h.appendChild(el('b','',i.name||i.code));h.appendChild(el('span','fst',new Array(i.stars+1).join('★')+new Array(6-i.stars).join('☆')));it.appendChild(h);if(i.comment)it.appendChild(el('div','fc',i.comment));it.appendChild(el('small','',(i.service?i.service+' · ':'')+i.code));body.appendChild(it)})
  }).catch(function(e){body.textContent='تعذّر تحميل التقييمات: '+e.message})}
function drawRecords(c){""", 1)
w = "var cx=all.filter(function(x){return x.status==='ملغي'});"
assert w in m
i = m.index(w)
j = m.index("c.appendChild(bar)", i) + len("c.appendChild(bar)")
m = m[:j] + ";if(FSA)drawFeedback(c)" + m[j:]
css = """.fbox{margin:14px 0;padding:14px;border:1.5px solid var(--line);border-radius:16px;background:#fff}
.fbox h4{margin:0 0 8px;font-size:16px}
.fsum{display:flex;align-items:center;gap:10px;margin-bottom:8px}.fsum b{font-size:34px;color:var(--brown)}.fsum small{color:var(--muted)}
.fstars{font-size:22px;letter-spacing:2px;background:linear-gradient(90deg,#e0a24a var(--p),#e4d8c4 var(--p));-webkit-background-clip:text;background-clip:text;color:transparent}
.fdist{display:flex;align-items:center;gap:8px;font-size:13px;margin:3px 0}.fdist span:first-child{width:34px}.fdist span:last-child{width:24px;text-align:end}
.fbar{flex:1;height:8px;background:#f0e6d3;border-radius:5px;overflow:hidden}.fbar i{display:block;height:100%;background:#e0a24a}
.fitem{padding:10px 0;border-top:1px dashed #e6dac6}.fh{display:flex;justify-content:space-between;gap:8px}.fst{color:#e0a24a;letter-spacing:1px}
.fc{margin:4px 0;font-size:14px;line-height:1.6}.fitem small{color:var(--muted)}
"""
k = ".chips2{"
if k in m:
    m = m.replace(k, css + k, 1)
else:
    m = m.replace("</style>", css + "</style>", 1)
wr('Admin.src.html', m)

# ---------------- customer ----------------
s = rd('Index.src.html')
wr('Index.src.before-rating.html', s)


def rep(p, q):
    global s
    assert p in s, p[:70]
    s = s.replace(p, q, 1)


rep('<div class="dsteps" id="dsteps"></div>', '''<div class="dsteps" id="dsteps"></div>
    <div class="rate" id="rate" style="display:none"><h4>كيف كانت تجربة الحجز؟</h4><p class="rsub">تقييمكِ يساعدنا على تحسين الخدمة 🤍</p>
      <div class="stars" id="stars" role="radiogroup" aria-label="تقييم التجربة"></div><div class="rlabel" id="rlabel"></div>
      <textarea id="rtext" maxlength="400" rows="3" placeholder="ما رأيكِ؟ أخبرينا كيف نصبح أفضل (اختياري)" style="display:none"></textarea>
      <button type="button" class="btn" id="rsend" style="display:none">إرسال تقييمي</button></div>''')
fr = open('rate_frag.js', encoding='utf8').read()
rep("function lastBooking(){", fr + "function lastBooking(){")
rep("S.doneFlag=true;clearDraft();document.body.classList.add('fin');", "S.doneFlag=true;clearDraft();document.body.classList.add('fin');initRate(r.id);")
css2 = """.rate{margin:18px 2px 0;padding:18px 16px;border-radius:20px;background:linear-gradient(180deg,#fffdf8,#fbf1dd);border:1.5px solid #e3c9a0;text-align:center}
.rate h4{margin:0;font:700 17px Cairo,sans-serif;color:var(--brown)}.rsub{margin:2px 0 10px;font-size:13.5px;color:var(--muted)}
.stars{display:flex;justify-content:center;gap:6px;direction:ltr}
.stars button{font-size:40px;line-height:1;background:none;border:0;padding:2px 3px;cursor:pointer;color:#e0d3bd;transition:transform .15s,color .15s}
.stars button.on{color:#e8a43a;text-shadow:0 3px 10px rgba(232,164,58,.5)}
.stars button:active{transform:scale(1.25)}
.stars button.pop{animation:starpop .35s ease}
@keyframes starpop{50%{transform:scale(1.4) rotate(-8deg)}}
.rlabel{min-height:26px;margin-top:4px;font:700 16px Cairo,sans-serif;color:var(--bronze-d)}
#rtext{display:block;width:100%;margin-top:8px;font:inherit;font-size:15px;padding:10px 12px;border:1.5px solid var(--line);border-radius:14px;resize:none}
#rsend{margin-top:10px;width:100%}
.rate.done .stars button{cursor:default}
.rthanks{font:700 17px Cairo,sans-serif;color:#2f6a3a;margin-top:6px}
"""
rep(".hint.ok{", css2 + ".hint.ok{")
wr('Index.src.html', s)
print('rating ok')
