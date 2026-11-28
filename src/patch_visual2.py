s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-visual2.html', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


# ---------- payment page ----------
rep('<div id="depcard" class="dep" style="display:none"></div>',
    '<div class="osum" id="osum"></div><div id="depcard" class="dep" style="display:none"></div><h4 class="paytitle">كيف تفضّلين التثبيت؟</h4>')
rep('<span class="tx"><b>شام كاش</b>', '<span class="rec">الأسرع · يثبّت حجزكِ</span><span class="tx"><b>شام كاش</b>')

# ---------- done page ----------
a = s.index('  <section id="done" aria-live="polite">')
b = s.index('</section>', a) + len('</section>')
old = s[a:b]
i = old.index('<div class="dact">')
j = old.index('</div>', old.index('id="done-wa"')) + 6
dact = old[i:j]
new = '''  <section id="done" aria-live="polite">
    <div class="burst" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><div class="tick">✓</div></div>
    <p class="dhello" id="dhello"></p><h2 id="dtitle">تم حجز الموعد</h2><p class="dnote" id="dnote"></p>
    <div class="ticket">
      <div class="thead"><b>جولي مود</b><small>بطاقة حجز · دمشق</small></div>
      <div class="rows">
        <div><span>الخدمة</span><b id="r-s"></b></div><div><span>التاريخ</span><b id="r-d"></b></div>
        <div><span>الوقت</span><b id="r-t"></b></div><div id="r-ap2row" style="display:none"><span>موعد الخدمة الثانية</span><b id="r-ap2"></b></div><div><span>السعر</span><b id="r-p"></b></div><div><span id="r-dpl">دفعة التثبيت</span><b id="r-dp"></b></div><div><span>الدفع</span><b id="r-m"></b></div>
      </div>
      <div class="tfoot"><small>رقم الحجز</small><b id="r-i" class="code"></b></div>
    </div>
    <div class="dsteps" id="dsteps"></div>
    ''' + dact + '''
  </section>'''
s = s[:a] + new + s[b:]

# JS: fill hello + next steps
rep("    S.doneFlag=true;clearDraft();document.body.classList.add('fin');",
    """    var fn=($('name').value.trim().split(/\\s+/)[0])||'';$('dhello').textContent=fn?('شكراً '+fn+' 🤍'):'شكراً لكِ 🤍';
    var stp=S.pay==='sham'?[['1','نراجع وصل التحويل','خلال وقت قصير'],['2','تصلكِ رسالة تأكيد','على واتساب بتثبيت الحجز'],['3','موعدكِ محجوز','نراكِ في جولي مود']]:[['1','احضري في أيام التثبيت','وادفعي دفعة التثبيت في الصالون'],['2','يتثبّت موعدكِ','بعد دفع دفعة التثبيت'],['3','نراكِ في جولي مود','في موعدكِ المحدد']];
    var dsb=$('dsteps');dsb.innerHTML='<h4>ماذا بعد؟</h4>';stp.forEach(function(x){var r=el('div','ds');r.appendChild(el('i','',x[0]));var t=el('div');t.appendChild(el('b','',x[1]));t.appendChild(el('span','',x[2]));r.appendChild(t);dsb.appendChild(r)});
    S.doneFlag=true;clearDraft();document.body.classList.add('fin');""")

# osum render
rep("function pingRefresh(){", """function renderOsum(){
  var b=$('osum');if(!b)return;b.innerHTML='';if(!WIZ||!S.service){b.style.display='none';return}b.style.display='';
  b.appendChild(el('h4','','ملخّص حجزكِ'));
  var rows=[['الخدمة',S.service.name]];
  var sl=S.slots;if(slotOk(sl[0])){if(S.split&&slotOk(sl[1])){rows.push(['الأولى',longDate(sl[0].date)+' · '+t12(sl[0].time)]);rows.push(['الثانية',longDate(sl[1].date)+' · '+t12(sl[1].time)])}else rows.push(['الموعد',longDate(sl[0].date)+' · '+t12(sl[0].time)])}
  rows.push(['السعر',withCur(priceNow(S.service))]);
  rows.forEach(function(r){var d=el('div','or');d.appendChild(el('span','',r[0]));d.appendChild(el('b','',r[1]));b.appendChild(d)})}
function pingRefresh(){renderOsum();""")

css = """/* ===== تحسين بصري: صفحة الدفع وشاشة النجاح ===== */
.osum{margin:0 0 14px;padding:14px 16px 8px;border-radius:18px;background:#fff;border:1.5px solid var(--line);box-shadow:0 10px 24px -18px rgba(80,55,35,.5)}
.osum h4{margin:0 0 6px;font:700 13px Cairo,sans-serif;color:var(--bronze-d);letter-spacing:.3px}
.osum .or{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-top:1px dashed #e6dac6;font-size:14.5px}
.osum .or:first-of-type{border-top:0}
.osum .or span{color:var(--muted);flex:none}.osum .or b{text-align:end;font-weight:600;color:var(--brown)}
.paytitle{margin:18px 2px 10px;font:700 16px Cairo,sans-serif;color:var(--brown)}
.dep{border:0;border-radius:20px;background:linear-gradient(135deg,#3b2a22,#5d4332);color:#f6e6c8;box-shadow:0 14px 28px -16px rgba(40,25,15,.7);position:relative;overflow:hidden}
.dep:before{content:"";position:absolute;inset-inline-end:-30px;top:-30px;width:110px;height:110px;border-radius:50%;background:radial-gradient(circle,rgba(255,217,160,.35),transparent 70%)}
.dep small{color:#d8c3a5}.dep b{color:#ffe2a8;font-size:32px}.dep .rest{color:#ecdcc3}
.pay{position:relative;border-radius:20px;padding:16px 14px;border:2px solid #eadfcb;box-shadow:0 8px 20px -16px rgba(80,55,35,.55);transition:transform .15s,box-shadow .2s}
.pay:active{transform:scale(.99)}
.pay .pi{width:50px;height:50px;border-radius:16px;background:linear-gradient(145deg,#fbefd9,#f1dcb8)}
.pay[aria-pressed=true]{border-color:var(--bronze);background:linear-gradient(180deg,#fffdf8,#fbf1dd)}
.pay[aria-pressed=true] .pi{background:linear-gradient(145deg,#c89a62,#9c6f3f);color:#fff}
.pay .rec{position:absolute;top:-11px;inset-inline-start:16px;background:linear-gradient(90deg,#2f6a3a,#4b8a55);color:#fff;font:700 11.5px Cairo,sans-serif;padding:3px 11px;border-radius:12px;box-shadow:0 4px 10px rgba(47,106,58,.35)}
.pbox{margin-top:16px;padding:16px 14px;border-radius:20px;background:#fff;border:1.5px solid var(--line);box-shadow:0 12px 26px -20px rgba(80,55,35,.6)}
#shamPay .pstep{position:relative;margin:22px 0 10px;padding-top:18px;border-top:1px dashed #e0d2bb;font-size:16.5px}
#shamPay .pstep:first-child{border-top:0;padding-top:0;margin-top:4px}
#shamPay .pstep i,.payamt+#shamPay .pstep i,.pstep i{width:30px;height:30px;background:linear-gradient(145deg,#c89a62,#8f6638);box-shadow:0 4px 10px rgba(143,102,56,.4)}
.qrcard{border:0;border-radius:22px;padding:16px;background:linear-gradient(180deg,#fffdf8,#f7ecd8);box-shadow:inset 0 0 0 1.5px #e3c9a0,0 14px 28px -20px rgba(80,55,35,.7)}
.qrimg{border:0;box-shadow:0 8px 20px -10px rgba(40,25,15,.45);border-radius:18px;padding:8px}
.qrbtn button{border-radius:12px;font-weight:600;padding:9px 18px;background:#fff;box-shadow:0 3px 8px rgba(80,55,35,.12);border:1.5px solid #e6d6ba}
#qrsave{background:linear-gradient(180deg,#b88a5a,#8f6638)!important;color:#fff!important;border-color:transparent!important}
.drop{border-radius:20px;border:2.5px dashed var(--bronze);background:linear-gradient(180deg,#fffaf0,#fbf0dc);padding:26px 14px;transition:background .2s,transform .15s}
.drop:active{transform:scale(.99)}
.drop svg{width:40px;height:40px;padding:8px;border-radius:50%;background:#fff;box-shadow:0 6px 14px -6px rgba(143,102,56,.6)}
.drop span{font:700 16px Cairo,sans-serif;color:var(--brown)}
.appnote{border-radius:14px}
.walrow{border-radius:14px}
/* شاشة النجاح */
#done{padding:26px 16px 120px}
body.fin .stepstrip{display:none}
.burst{position:relative;width:112px;height:112px;margin:8px auto 4px}
#done .burst .tick{position:absolute;inset:14px;width:auto;height:auto;margin:0;border-radius:50%;background:linear-gradient(145deg,#4b9b5c,#2f6a3a);font-size:44px;box-shadow:0 14px 28px -8px rgba(47,106,58,.6),0 0 0 8px rgba(75,155,92,.16);animation:tickpop .6s cubic-bezier(.2,1.4,.4,1) both}
@keyframes tickpop{from{transform:scale(.2);opacity:0}to{transform:scale(1);opacity:1}}
.burst i{position:absolute;left:50%;top:50%;width:8px;height:8px;margin:-4px;border-radius:50%;opacity:0;animation:spark 1.1s ease-out .25s both}
.burst i:nth-child(3n){background:#e0a95e}.burst i:nth-child(3n+1){background:#b5655a;width:6px;height:6px}.burst i:nth-child(3n+2){background:#4b9b5c;border-radius:2px}
.burst i:nth-child(1){--a:0deg}.burst i:nth-child(2){--a:30deg}.burst i:nth-child(3){--a:60deg}.burst i:nth-child(4){--a:90deg}.burst i:nth-child(5){--a:120deg}.burst i:nth-child(6){--a:150deg}.burst i:nth-child(7){--a:180deg}.burst i:nth-child(8){--a:210deg}.burst i:nth-child(9){--a:240deg}.burst i:nth-child(10){--a:270deg}.burst i:nth-child(11){--a:300deg}.burst i:nth-child(12){--a:330deg}
@keyframes spark{0%{opacity:1;transform:rotate(var(--a)) translateY(0) scale(1)}100%{opacity:0;transform:rotate(var(--a)) translateY(-70px) scale(.4)}}
.dhello{margin:6px 0 0;font:700 16px Cairo,sans-serif;color:var(--bronze-d)}
#done h2{font-size:26px;margin:2px 0 6px}
.dnote{font-size:15px}
.ticket{position:relative;margin:20px 2px 0;border-radius:22px;background:#fff;text-align:start;box-shadow:0 18px 36px -18px rgba(60,40,25,.55),0 0 0 1px #eadfcb;overflow:hidden}
.thead{padding:14px 18px;background:linear-gradient(135deg,#3b2a22,#5d4332);color:#f6e6c8;display:flex;justify-content:space-between;align-items:baseline}
.thead b{font:700 19px Cairo,sans-serif;color:#ffe2a8}.thead small{color:#d8c3a5;font-size:12.5px}
.ticket .rows{margin:0;padding:6px 18px 4px;border-top:0}
.ticket .rows div{padding:10px 0;border-bottom:1px dashed #e6dac6}
.ticket .rows div:last-child{border-bottom:0}
.ticket .rows b{text-align:end;font-weight:600}
.tfoot{position:relative;margin-top:6px;padding:16px 18px 18px;text-align:center;background:#fbf4e6;border-top:2px dashed #dcc9a6}
.tfoot:before,.tfoot:after{content:"";position:absolute;top:-11px;width:20px;height:20px;border-radius:50%;background:var(--ivory)}
.tfoot:before{inset-inline-start:-10px}.tfoot:after{inset-inline-end:-10px}
.tfoot small{display:block;color:var(--muted);font-size:12.5px;letter-spacing:.5px}
.tfoot .code{display:block;font:700 30px Cairo,sans-serif;letter-spacing:3px;color:var(--brown);direction:ltr;margin-top:2px}
.dsteps{margin:18px 2px 0;padding:14px 16px;border-radius:20px;background:#fff;border:1.5px solid var(--line);text-align:start}
.dsteps h4{margin:0 0 8px;font:700 15px Cairo,sans-serif;color:var(--brown)}
.dsteps .ds{display:flex;gap:12px;align-items:flex-start;padding:7px 0;position:relative}
.dsteps .ds:not(:last-child):before{content:"";position:absolute;inset-inline-start:13px;top:36px;bottom:-8px;width:2px;background:#eadbc0}
.dsteps .ds i{flex:none;width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(145deg,#c89a62,#8f6638);color:#fff;font:700 13px Cairo,sans-serif;font-style:normal;position:relative;z-index:1}
.dsteps .ds b{display:block;font:700 14.5px Cairo,sans-serif;color:var(--brown)}.dsteps .ds span{font-size:13px;color:var(--muted)}
.dact{margin-top:18px;display:grid;gap:10px}
.dact .btn{border-radius:16px;padding:15px;box-shadow:0 8px 18px -10px rgba(143,102,56,.8)}
.dact .btn.ghost{background:#fff;color:var(--brown);border:1.5px solid var(--line);box-shadow:none}
#addnew{background:#fff;color:var(--bronze-d);border:2px solid var(--bronze);box-shadow:none}
.dact .hint{margin:-4px 0 4px!important;font-size:13px}
.dact .wabtn{border-radius:16px}
"""
rep(".hint.ok{", css + ".hint.ok{")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('visual2 ok')
