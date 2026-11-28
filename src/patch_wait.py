s = open('Index.src.html', encoding='utf8', newline='').read()
open('Index.src.before-wait.html', 'w', encoding='utf8', newline='').write(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep('<main id="flow">', '''<div id="waitcard" class="waitcard" style="display:none" role="timer" aria-live="off">
    <i class="wsp w1">✨</i><i class="wsp w2">🎉</i><i class="wsp w3">✨</i>
    <div class="wc-t">العدّ التنازلي بدأ!</div>
    <div class="wc-s">يفتح الحجز بعد</div>
    <div class="wc-cd"><div><b id="wd">--</b><small>يوم</small></div><div><b id="wh">--</b><small>ساعة</small></div><div><b id="wm">--</b><small>دقيقة</small></div><div class="ws"><b id="ws">--</b><small>ثانية</small></div></div>
    <p class="wc-n">نحن متحمّسون لاستقبالكِ 🤍 تصفّحي الخدمات الآن وجهّزي اختياركِ، لتكوني من أوائل الحاجزات!</p>
  </div>
  <main id="flow">''')

# tick: update wait card
rep("  $('offer').classList.toggle('end',ph==='end');",
    "  waitUpdate(ph,left);\n  $('offer').classList.toggle('end',ph==='end');")
rep("function tick(){", """var WAS_SOON=false;
function waitUpdate(ph,left){
  var w=$('waitcard');if(!w)return;
  if(ph==='soon'){
    WAS_SOON=true;w.style.display='';
    var t=Math.max(0,Math.floor(left/1000));
    $('wd').textContent=Math.floor(t/86400);$('wh').textContent=pad(Math.floor(t%86400/3600));$('wm').textContent=pad(Math.floor(t%3600/60));$('ws').textContent=pad(t%60);
    var sb=$('ws');sb.classList.remove('tk');void sb.offsetWidth;sb.classList.add('tk')
  }else{
    w.style.display='none';
    if(WAS_SOON){WAS_SOON=false;flash('🎉 فُتح الحجز الآن! اختاري خدمتكِ')}
  }}
function tick(){""")

css = """.waitcard{position:relative;margin:4px 0 14px;padding:22px 16px 18px;border-radius:24px;text-align:center;color:#f6e6c8;background:linear-gradient(145deg,#2b1d17,#4a3228 55%,#6b4a30);box-shadow:0 18px 38px -18px rgba(43,29,23,.8);overflow:hidden}
.waitcard:before{content:"";position:absolute;inset:-40% -20% auto auto;width:260px;height:260px;border-radius:50%;background:radial-gradient(circle,rgba(255,217,160,.35),transparent 70%);animation:wglow 3s ease-in-out infinite}
@keyframes wglow{50%{transform:scale(1.25);opacity:.6}}
.wc-t{position:relative;font:900 26px Cairo,sans-serif;color:#ffe2a8;text-shadow:0 4px 18px rgba(255,200,120,.45)}
.wc-s{position:relative;margin-top:2px;font-size:16px;color:#ecdcc3}
.wc-cd{position:relative;display:flex;justify-content:center;gap:9px;margin:14px 0 10px;direction:rtl}
.wc-cd div{min-width:68px;padding:10px 4px 8px;border-radius:16px;background:rgba(255,255,255,.1);border:1px solid rgba(255,226,168,.35);backdrop-filter:blur(2px)}
.wc-cd b{display:block;font:900 34px/1.1 Cairo,sans-serif;color:#fff;font-variant-numeric:tabular-nums}
.wc-cd small{display:block;margin-top:2px;font-size:12.5px;color:#d8c3a5}
.wc-cd .ws b{color:#ffd9a0}.wc-cd .ws b.tk{animation:wtk .5s ease-out}
@keyframes wtk{0%{transform:scale(1.25);color:#fff}100%{transform:scale(1)}}
.wc-n{position:relative;margin:4px 6px 0;font-size:14.5px;line-height:1.7;color:#f6e6c8}
.wsp{position:absolute;font-style:normal;font-size:20px;animation:wfloat 3s ease-in-out infinite;opacity:.9}
.wsp.w1{top:12px;inset-inline-start:16px}.wsp.w2{top:46px;inset-inline-end:14px;animation-delay:.8s;font-size:24px}.wsp.w3{bottom:20px;inset-inline-start:22px;animation-delay:1.5s}
@keyframes wfloat{50%{transform:translateY(-8px) rotate(10deg)}}
body.wiz.cat .stepstrip{display:none}
"""
rep(".hint.ok{", css + ".hint.ok{")
open('Index.src.html', 'w', encoding='utf8', newline='').write(s)
print('wait ok')
