m = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-switch.html', 'w', encoding='utf8').write(m)
a = "  if(b.hasReceipt){var rb=el('div','rbox');d.appendChild(rb);showReceiptInto(b,rb)}"
assert a in m
m = m.replace(a, """  if(b.swReq){var sw=el('div','dcard');sw.style.cssText='background:#fff3de;border:2px solid #d9a96a;padding:12px;margin:8px 0;border-radius:14px';
    sw.appendChild(el('b','','🔔 الزبونة غيّرت رأيها وطلبت الدفع عبر شام كاش'));
    sw.appendChild(el('div','','المبلغ الذي ستحوّله: '+withCur(b.swReq.payAmount)+' · راجعي الوصل أدناه ثم اعتمدي التحويل'));
    var sb=el('button','btn','اعتماد التحويل إلى شام كاش');sb.type='button';sb.style.marginTop='8px';
    sb.onclick=function(){sb.disabled=true;sb.textContent='جارٍ الاعتماد…';call('adminSwitchToSham',A.token,b.id).then(function(){[].slice.call(document.querySelectorAll('.shade.det')).forEach(function(x){x.remove()});toast('تم تحويل الحجز إلى شام كاش، وهو الآن بانتظار تأكيدكِ.');load(true)}).catch(function(e){sb.disabled=false;sb.textContent='اعتماد التحويل إلى شام كاش';toast(e.message)})};
    sw.appendChild(sb);d.appendChild(sw)}
""" + a, 1)
open('Admin.src.html', 'w', encoding='utf8').write(m)

s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-switch.html', 'w', encoding='utf8').write(s)


def rep(x, y):
    global s
    assert x in s, x[:60]
    s = s.replace(x, y, 1)


rep('<button type="button" class="wabtn" id="done-wa" style="border:0;cursor:pointer">',
    '<button type="button" class="btn ghost" id="switchsham" style="display:none">غيّرتِ رأيكِ؟ ادفعي الآن عبر شام كاش</button><button type="button" class="wabtn" id="done-wa" style="border:0;cursor:pointer">')
fn = open('switch_frag.js', encoding='utf8').read()
rep("function lastBooking(){", fn + "function lastBooking(){")
rep("    var x=el('button','btn ghost full','إغلاق');x.type='button';x.style.marginTop='8px';x.onclick=close;s.appendChild(x)})}\n/*FRAGMARK*/" if False else "    var x=el('button','btn ghost full','إغلاق');x.type='button';x.style.marginTop='8px';x.onclick=close;s.appendChild(x)})}\n/* ----- زبونة حجزت",
    "    if(canSwitch(last)){var sw=el('button','btn ghost full','غيّرتِ رأيكِ؟ ادفعي الآن عبر شام كاش');sw.type='button';sw.style.marginTop='8px';sw.onclick=function(){close();switchSheet(last)};s.appendChild(sw)}\n    var x=el('button','btn ghost full','إغلاق');x.type='button';x.style.marginTop='8px';x.onclick=close;s.appendChild(x)})}\n/* ----- زبونة حجزت")
rep("$('savecard').onclick=function(){saveCardImage(lastB)};",
    "$('savecard').onclick=function(){saveCardImage(lastB)};var ssb=$('switchsham');if(ssb){ssb.style.display=canSwitch(lastB)?'':'none';ssb.onclick=function(){switchSheet(lastB)}};")
css = """.swopts{display:flex;gap:8px;margin:10px 0}
.swo{flex:1;font:inherit;background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:10px 6px;cursor:pointer;display:flex;flex-direction:column;gap:2px;color:var(--brown)}
.swo span{font-size:13px;color:var(--muted)}
.swo[aria-pressed=true]{border-color:var(--bronze);background:#fff3de;box-shadow:0 0 0 2px rgba(168,123,79,.25)}
.swqr{display:block;width:min(70%,220px);margin:8px auto;border-radius:12px}
"""
rep(".hint.ok{", css + ".hint.ok{")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('switch ok')
