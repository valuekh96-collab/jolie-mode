import re

COMBO_JS = r"""/* جمع خدمتين: مجموع لكل عملة، ويُجمع النص بـ « + » */
function fsNum(s,on){var u=on&&s.offer>0;return {lo:u?s.offer:s.price,hi:u?s.offerHi:s.priceHi,from:!!s.from}}
function fsDepNum(s,on){
  var a=fsNum(s,on),P=S.setup&&S.setup.pay&&S.setup.pay.depPct;P=(P==null||isNaN(Number(P)))?30:Number(P);
  if(s.deposit>0)return {lo:s.deposit,hi:0,from:false};
  if(s.depFull||!(P>0&&P<100))return a;
  var rd=function(n){return s.cur==='$'?Math.round(n):Math.round(n/10)*10};
  return {lo:rd(a.lo*P/100),hi:a.hi&&a.hi>a.lo?rd(a.hi*P/100):0,from:a.from}}
function fsSum(parts,on,fn){var g={};parts.forEach(function(s){var k=fsCur(s),n=fn(s,on),x=g[k]=g[k]||{lo:0,hi:0,from:false};x.lo+=n.lo;x.hi+=(n.hi&&n.hi>n.lo?n.hi:n.lo);x.from=x.from||n.from});return g}
function fsLabel(g){var keys=Object.keys(g).sort(),multi=keys.length>1;return keys.map(function(k){var x=g[k];return (x.from?'ابتداءً من ':'')+(x.hi>x.lo?x.lo+'–'+x.hi:String(x.lo))+(k==='$'?'$':(multi?' ل.س':''))}).join(' + ')}
function fsComboPrice(parts,on){return fsLabel(fsSum(parts,on,fsNum))}
function fsComboDep(parts,on){return fsLabel(fsSum(parts,on,fsDepNum))}
"""


def patch_fs(s):
    def rep(a, b):
        nonlocal s
        assert a in s, a[:70]
        s = s.replace(a, b, 1)
    rep("function fsCode(){", COMBO_JS + "function fsCode(){")
    rep("  var svc=(S.setup&&S.setup.services||[]).filter(function(x){return x.id===d.serviceId})[0];\n  function bad(m){return Promise.reject(new Error(m))}\n  if(!svc)return bad('هذه الخدمة لم تعد متاحة. حدّثي الصفحة.');",
        """  var ids=(d.serviceIds&&d.serviceIds.length?d.serviceIds:[d.serviceId]),all=(S.setup&&S.setup.services||[]);
  var parts=ids.map(function(id){return all.filter(function(x){return x.id===id})[0]});
  function bad(m){return Promise.reject(new Error(m))}
  if(parts.length>2||parts.some(function(p){return !p})||(parts.length===2&&parts[0].id===parts[1].id))return bad('هذه الخدمة لم تعد متاحة. حدّثي الصفحة.');
  var svc=parts[0],svc2=parts[1]||null;""")
    rep("  var price=fsPrice(svc,on),dep=fsDep(svc,on),status=", "  var price=fsComboPrice(parts,on),dep=fsComboDep(parts,on),status=")
    rep("service:svc.name,duration:0,price:price,deposit:dep,pay:d.pay,status:status};", "service:parts.map(function(p){return p.name}).join(' + '),duration:0,price:price,deposit:dep,pay:d.pay,status:status};")
    rep("serviceId:fsStr(svc.id),serviceName:fsStr(svc.name),date:", "serviceId:fsStr(svc.id),serviceName:fsStr(svc.name),serviceId2:fsStr(svc2?svc2.id:''),serviceName2:fsStr(svc2?svc2.name:''),date:")
    return s


# ---- fs_customer.js (standalone copy) ----
f = open('fs_customer.js', encoding='utf8').read()
open('fs_customer.before-multi.js', 'w', encoding='utf8').write(f)
f = patch_fs(f)
open('fs_customer.js', 'w', encoding='utf8').write(f)

# ---- Index.src.html ----
s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-multi.html', 'w', encoding='utf8').write(s)
s = patch_fs(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


# css + container
rep(".cathint{", """.selbar{margin:12px 0 0;padding:12px 14px;border:1.5px solid var(--bronze);border-radius:14px;background:#fbf3e6}
.selbar h4{margin:0 0 6px;font:700 15px Cairo,sans-serif;color:var(--bronze-d)}
.selbar .chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}
.selbar .chip{display:inline-flex;align-items:center;gap:6px;background:#fff;border:1.5px solid var(--line);border-radius:99px;padding:3px 6px 3px 12px;font-size:14px}
.selbar .chip button{border:0;background:#efe4d0;border-radius:50%;width:22px;height:22px;line-height:20px;cursor:pointer;color:var(--brown)}
.selbar .tot{font-weight:700;margin:4px 0}
.selbar .go2{margin-top:8px;width:100%}
.cathint{""")
rep('<div id="e1"></div>', '<div id="e1"></div><div id="selbar" class="selbar" style="display:none"></div>')
# selection state + helpers (before renderServices)
rep("function renderServices(){", r"""var MULTI=!!FS;S.sel=[];
function isSel(s){if(MULTI){for(var i=0;i<S.sel.length;i++)if(S.sel[i].id===s.id)return true;return false}return !!(S.service&&S.service.id===s.id)}
function grpKey(s){var p=s.name.split(' | ');return p.length>1?p[0]:null}
function makeCombo(l){if(l.length===1)return l[0];
  return {combo:true,parts:l,id:l.map(function(x){return x.id}).join('+'),name:l.map(function(x){return x.name}).join(' + '),category:l[0].category,
    duration:l.reduce(function(a,x){return a+(x.duration||0)},0),price:0,offer:0,priceHi:0,offerHi:0,from:false,cur:'',deposit:0,depFull:false}}
function selHint(m){var e=$('e1');e.innerHTML='';if(!m)return;var d=el('div','msg',m);e.appendChild(d);setTimeout(function(){if(d.parentNode)d.remove()},4000)}
function renderSelbar(){
  var b=$('selbar');if(!MULTI||!S.sel.length||!S.bookOpen){b.style.display='none';return}
  b.style.display='';b.innerHTML='';b.appendChild(el('h4','','الخدمات المختارة ('+S.sel.length+' من 2)'));
  var ch=el('div','chips');S.sel.forEach(function(x){var c=el('span','chip',x.name),r=el('button','','✕');r.type='button';r.setAttribute('aria-label','إزالة');r.onclick=function(){chooseService(x)};c.appendChild(r);ch.appendChild(c)});b.appendChild(ch);
  b.appendChild(el('div','tot','المجموع: '+withCur(priceNow(S.service))));
  if(S.sel.length===1)b.appendChild(el('div','hint','يمكنكِ إضافة خدمة ثانية من أي تصنيف، أو متابعة الحجز بهذه الخدمة.'));
  var g=el('button','btn ok go2','متابعة: اختيار الموعد');g.type='button';
  g.onclick=function(){$('s1').classList.add('done');$('s2').classList.remove('off');$('s2').scrollIntoView({behavior:'smooth',block:'start'})};b.appendChild(g)}
function renderServices(){""")
rep("var card=el('div','svc grp'+(S.service&&opts.indexOf(S.service)>=0?' sel':''));", "var card=el('div','svc grp'+(opts.some(isSel)?' sel':''));")
rep("b.setAttribute('aria-pressed',!!(S.service&&S.service.id===o.id));b.dataset.id=o.id;", "b.setAttribute('aria-pressed',isSel(o));b.dataset.id=o.id;")
rep("c.setAttribute('aria-pressed',!!(S.service&&S.service.id===s.id));", "c.setAttribute('aria-pressed',isSel(s));")
rep("function chooseService(s){\n  if(!S.bookOpen)return;\n", r"""function chooseService(s){
  if(!S.bookOpen)return;
  if(MULTI){
    var at=-1,i;for(i=0;i<S.sel.length;i++)if(S.sel[i].id===s.id)at=i;
    if(at>=0)S.sel.splice(at,1);
    else{var g=grpKey(s);if(g)for(i=0;i<S.sel.length;i++)if(grpKey(S.sel[i])===g){S.sel.splice(i,1);break}
      if(S.sel.length>=2){selHint('يمكنكِ اختيار خدمتين كحدٍّ أقصى. أزيلي واحدة لاختيار غيرها.');return}
      S.sel.push(s)}
    S.service=S.sel.length?makeCombo(S.sel):null;S.time='';renderServices();renderSelbar();scheduleSave();
    if(!S.service){['s2','s3','s4'].forEach(function(x){$(x).classList.add('off')});$('s1').classList.remove('done');update();return}
    $('s2').classList.remove('off');if(S.date)loadTimes();update();
    if(S.sel.length===2){$('s1').classList.add('done');setTimeout(function(){$('s2').scrollIntoView({behavior:'smooth',block:'start'})},320)}
    return}
""")
# price and deposit for combos
rep("function priceNow(s){\n  var on=S.offerActive&&s.offer>0;", "function priceNow(s){\n  if(s.combo)return fsComboPrice(s.parts,S.offerActive);\n  var on=S.offerActive&&s.offer>0;")
rep("function depositInfo(s){\n", r"""function depositInfo(s){
  if(s.combo){
    var on=S.offerActive,gp=fsSum(s.parts,on,fsNum),gd=fsSum(s.parts,on,fsDepNum),keys=Object.keys(gd),one=keys.length===1,k=keys[0],cu=one?(k==='$'?'$':'ل.س'):'';
    var pl=fsLabel(gp),dl=fsLabel(gd),exact=one&&!gp[k].from&&gp[k].hi<=gp[k].lo&&!gd[k].from&&gd[k].hi<=gd[k].lo,rest=exact?gp[k].lo-gd[k].lo:0;
    var P=(S.setup&&S.setup.pay&&S.setup.pay.depPct);P=(P==null||isNaN(Number(P)))?30:Number(P);
    var cust=s.parts.some(function(x){return x.deposit>0}),pct=(!cust&&P>0&&P<100&&!s.parts.some(function(x){return x.depFull}))?P:0;
    return {amt:dl,custom:dl!==pl,rest:rest>0?rest:0,cur:cu,pct:pct}}
""")
# draft: save/restore the list of services
rep("localStorage.setItem(DK,JSON.stringify({sid:S.service.id,date:S.date,", "localStorage.setItem(DK,JSON.stringify({sid:S.service.id,sids:MULTI?S.sel.map(function(x){return x.id}):null,date:S.date,")
rep("""  var svc=S.setup.services.filter(function(x){return x.id===d.sid})[0];
  if(!svc)return false;
  S.service=svc;S.cat=svc.category;renderCats();renderServices();$('s1').classList.add('done');$('s2').classList.remove('off');""",
    """  var svc=S.setup.services.filter(function(x){return x.id===d.sid})[0];
  if(MULTI&&d.sids&&d.sids.length){var l=d.sids.map(function(id){return S.setup.services.filter(function(x){return x.id===id})[0]}).filter(Boolean);if(l.length){S.sel=l.slice(0,2);svc=makeCombo(S.sel)}else svc=null}
  else if(MULTI&&svc)S.sel=[svc];
  if(!svc)return false;
  S.service=svc;S.cat=(svc.parts?svc.parts[0]:svc).category;renderCats();renderServices();renderSelbar();$('s1').classList.add('done');$('s2').classList.remove('off');""")
# refresh keeps the selection after a setup refresh
rep("  var keep=S.service&&S.service.id;\n  S.setup=s;", "  var keep=S.service&&S.service.id,keepSel=MULTI?S.sel.map(function(x){return x.id}):null;\n  S.setup=s;")
rep("  if(keep)S.service=s.services.filter(function(x){return x.id===keep})[0]||null;\n  initOffer();",
    "  if(MULTI){S.sel=keepSel.map(function(id){return s.services.filter(function(x){return x.id===id})[0]}).filter(Boolean);S.service=S.sel.length?makeCombo(S.sel):null}\n  else if(keep)S.service=s.services.filter(function(x){return x.id===keep})[0]||null;\n  initOffer();")
rep("if(!S.bookOpen&&S.service){S.service=null}}", "if(!S.bookOpen&&S.service){S.service=null;S.sel=[]}}")
rep("  var req=call('bookAppointment',{serviceId:S.service.id,date:S.date,", "  var req=call('bookAppointment',{serviceId:S.sel.length?S.sel[0].id:S.service.id,serviceIds:MULTI?S.sel.map(function(x){return x.id}):null,date:S.date,")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('client ok')

# ---- admin adapter: show both services ----
a = open('../firebase/admin-adapter.js', encoding='utf8').read()
x = "service: d.serviceName, price:"
assert x in a
a = a.replace(x, "service: d.serviceName + (d.serviceId2 ? ' + ' + d.serviceName2 : ''), price:", 1)
open('../firebase/admin-adapter.js', 'w', encoding='utf8').write(a)

# ---- rules ----
r = open('../firebase/firestore.rules.tpl', encoding='utf8').read()
x = "'pay', 'txn', 'status', 'createdAt', 'reg'];"
assert x in r
r = r.replace(x, "'pay', 'txn', 'status', 'createdAt', 'reg', 'serviceId2', 'serviceName2'];", 1)
x = "&& d.serviceName == c.services[d.serviceId].name\n"
assert x in r
r = r.replace(x, x + """        && d.serviceId2 is string && d.serviceName2 is string
        && (d.serviceId2 == ''
              ? d.serviceName2 == ''
              : (d.serviceId2 != d.serviceId
                 && c.services.keys().hasAny([d.serviceId2])
                 && c.services[d.serviceId2].available == true
                 && d.serviceName2 == c.services[d.serviceId2].name))
""", 1)
r = r.replace("d.price is string && d.price.size() >= 1 && d.price.size() <= 40", "d.price is string && d.price.size() >= 1 && d.price.size() <= 80")
r = r.replace("d.deposit is string && d.deposit.size() <= 40", "d.deposit is string && d.deposit.size() <= 80")
open('../firebase/firestore.rules.tpl', 'w', encoding='utf8').write(r)

# ---- rules tests ----
t = open('../firebase/tests/rules.test.mjs', encoding='utf8').read()
t = t.replace("serviceName: 'جلسة تنظيف بشرة هايدرافيشل',\n", "serviceName: 'جلسة تنظيف بشرة هايدرافيشل', serviceId2: '', serviceName2: '',\n", 1) if "serviceName: 'جلسة تنظيف بشرة هايدرافيشل',\n" in t else t
if "serviceId2: ''" not in t:
    t = t.replace("serviceName: 'جلسة تنظيف بشرة هايدرافيشل', date:", "serviceName: 'جلسة تنظيف بشرة هايدرافيشل', serviceId2: '', serviceName2: '', date:", 1)
assert "serviceId2: ''" in t
t = t.replace("  'price too long': () => book(anon(), booking({ price: 'x'.repeat(41) })),", "  'price too long': () => book(anon(), booking({ price: 'x'.repeat(81) })),")
t = t.replace("'price too long'", "'price too long'")
extra = """  'second service same as the first': () => book(anon(), booking({ serviceId2: 'hydra', serviceName2: 'جلسة تنظيف بشرة هايدرافيشل' })),
  'second service unknown': () => book(anon(), booking({ serviceId2: 'nope', serviceName2: 'x' })),
  'second service unavailable': () => book(anon(), booking({ serviceId2: 'hidden', serviceName2: 'مخفية' })),
  'second service name mismatch': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: 'غير القص' })),
  'second name without second id': () => book(anon(), booking({ serviceId2: '', serviceName2: 'قص' })),
  'second id without second name': () => book(anon(), booking({ serviceId2: 'cut', serviceName2: '' })),
"""
t = t.replace("  'code malformed':", extra + "  'code malformed':", 1)
t = t.replace("await t('accepted: today as the date'", """await t('accepted: two different services in one booking', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ serviceId2: 'cut', serviceName2: 'قص', price: '2000 ل.س + 30$', deposit: '600' }))); })());
await t('accepted: today as the date'""", 1)
open('../firebase/tests/rules.test.mjs', 'w', encoding='utf8').write(t)
print('rules ok')
