s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-timehint.html', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


# headings
rep('<div class="cal"><div class="cal-h">', '<h4 class="pstep" style="margin-top:4px"><i>1</i>اختاري اليوم</h4><div class="cal"><div class="cal-h">')
rep('<div id="clockbox"></div>', '<h4 class="pstep" id="timehead"><i>2</i>اختاري الساعة</h4><div id="clockbox"></div><button type="button" id="timepill" class="timepill" style="display:none">اختاري الساعة ↓</button>')

# placeholder when no date
rep("function clockClear(){var c=$('clockbox');if(c)c.innerHTML='';CLK.list=[];CLK.hi=-1}",
    "function clockClear(){var c=$('clockbox');if(c)c.innerHTML=S.date?'':'<div class=\"c-ph\"><svg viewBox=\"0 0 32 32\" aria-hidden=\"true\"><circle cx=\"16\" cy=\"16\" r=\"12\"/><path d=\"M16 9v7l5 3\"/></svg><span>بعد اختيار اليوم تظهر هنا الساعة لتحديد وقت موعدكِ</span></div>';CLK.list=[];CLK.hi=-1}")

# need-ping on the wrap + pill logic
rep("function pingRefresh(){", """var CVIS=false,cvObs=null;
function timePill(){
  var p=$('timepill');if(!p)return;
  if(!cvObs&&window.IntersectionObserver&&$('clockbox')){cvObs=new IntersectionObserver(function(en){CVIS=en[0].isIntersecting;timePill()},{threshold:.35});cvObs.observe($('clockbox'))}
  var show=!!(WIZ&&S.step===2&&S.date&&!S.time&&CLK.hi>=CLK.lo&&!CVIS);
  p.style.display=show?'':'none';
  var w=document.querySelector('.c-wrap');if(w)w.classList.toggle('need',!!(WIZ&&S.step===2&&S.date&&!S.time))}
function pingRefresh(){timePill();""")
rep("function update(){pingRefresh();", "function update(){pingRefresh();") if False else None
open('Index.src.html', 'w', encoding='utf8').write(s)

s = open('Index.src.html', encoding='utf8').read()
# pill click (once)
rep("$('wz-next').onclick=goNext;", "$('timepill').onclick=function(){$('clockbox').scrollIntoView({behavior:'smooth',block:'center'})};$('wz-next').onclick=goNext;")
css = """.c-ph{display:flex;align-items:center;justify-content:center;gap:10px;margin:2px 0 8px;padding:16px 14px;border:2px dashed var(--line);border-radius:16px;background:#fff;color:var(--muted);font-size:14.5px;line-height:1.5;text-align:center}
.c-ph svg{flex:none;width:34px;height:34px;fill:none;stroke:var(--bronze);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.c-wrap{padding:12px 8px;border-radius:18px;border:2px solid transparent}
.c-wrap.need{border-color:var(--bronze);background:#fff8ec;animation:ripple2 1.7s ease-out infinite}
.timepill{position:fixed;inset-inline:0;margin:0 auto;width:max-content;bottom:118px;z-index:8;font:700 15px Cairo,sans-serif;color:#fff;background:linear-gradient(180deg,#b88a5a,#8f6638);border:0;border-radius:22px;padding:10px 20px;box-shadow:0 6px 16px rgba(80,50,25,.4);cursor:pointer;animation:pillb 1.4s ease-in-out infinite}
@keyframes pillb{50%{transform:translateY(5px)}}
"""
rep(".hint.ok{", css + ".hint.ok{")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('timehint ok')
