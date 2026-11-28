s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-cards.html', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


# 1) storage helpers + lastBooking
i = s.index("function lastBooking(){")
j = s.index("function renderLastBanner(){")
helpers = """var BK='jm_bk';
function savedList(){var a=null;try{a=JSON.parse(localStorage.getItem(BK)||'null')}catch(e){}
  if(!a){a=[];try{var l=JSON.parse(localStorage.getItem('jm_last')||'null');if(l&&l.rec)a=[l]}catch(e){}}
  var now=Date.now();return a.filter(function(x){return x&&x.rec&&now-(x.at||0)<45*86400000})}
function putSaved(l){var a=savedList().filter(function(x){return x.rec.id!==l.rec.id});a.unshift(l);try{localStorage.setItem(BK,JSON.stringify(a.slice(0,20)))}catch(e){}}
function lastBooking(){return savedList()[0]||null}
"""
s = s[:i] + helpers + s[j:]

# 2) save on success + switch
rep("last.switched=1;try{localStorage.setItem('jm_last',JSON.stringify(last))}catch(e){}", "last.switched=1;putSaved(last)")
rep("try{localStorage.setItem('jm_last',JSON.stringify(lastB))}catch(e){}", "putSaved(lastB)")

# 3) banner -> list + carousel
i = s.index("function renderLastBanner(){")
j = s.index("function nameOk(){") if False else s.index("\n", s.index("s1.insertBefore(d,h2.nextSibling)}", i)) + 1
banner = """function renderLastBanner(){
  var old=document.getElementById('lastcard');if(old)old.remove();var a=savedList();
  var pn=$('phnote');if(pn)pn.style.display=a.length?'block':'none';
  if(!a.length||S.doneFlag||!WIZ)return;
  var d=el('div','lastcard');d.id='lastcard';
  d.appendChild(el('span','',a.length===1?'لديكِ بطاقة حجز محفوظة: '+(a[0].rec.id||'')+' · '+longDate(a[0].rec.date):'لديكِ '+a.length+' بطاقات حجز محفوظة'));
  var b=el('button','',a.length===1?'عرض البطاقة':'عرض البطاقات');b.type='button';b.onclick=function(){showCards(a,0)};d.appendChild(b);
  var s1=$('s1'),h2=s1.querySelector('h2');s1.insertBefore(d,h2.nextSibling)}
function showLastCard(last){showCards([last],0)}
function showCards(list,start){
  sheet2(function(s,close){
    var idx=start||0;
    s.appendChild(el('h3','',list.length>1?'بطاقات حجزكِ ('+list.length+')':'بطاقة حجزكِ'));
    var cnt=el('div','cardcnt');s.appendChild(cnt);
    var car=el('div','cardcar');s.appendChild(car);
    list.forEach(function(l,i){
      var sl=el('div','cslide'),img=el('img','cardimg');img.alt='بطاقة الحجز';sl.appendChild(img);
      sl.appendChild(el('div','cname',(l.name||'')+' · '+(l.rec.service||'')));
      cardCanvas(l).then(function(c){img.src=c.toDataURL('image/png')});car.appendChild(sl)});
    var acts=el('div','cardacts');s.appendChild(acts);
    function slideW(){return car.clientWidth||1}
    function paint(){
      cnt.textContent=list.length>1?('البطاقة '+(idx+1)+' من '+list.length+(list.length>1?' · مرّري يميناً ويساراً للتنقل':'')):'';
      acts.innerHTML='';var l=list[idx];
      var sv=el('button','btn full','حفظ هذه البطاقة كصورة');sv.type='button';sv.onclick=function(){saveCardImage(l)};acts.appendChild(sv);
      if(canSwitch(l)){var sw=el('button','btn ghost full','غيّرتِ رأيكِ؟ ادفعي الآن عبر شام كاش');sw.type='button';sw.onclick=function(){close();switchSheet(l)};acts.appendChild(sw)}
      var w=el('button','wabtn','تواصلي معنا عبر واتساب');w.type='button';w.style.border='0';w.onclick=function(){close();waSheet('مرحباً جولي مود 🤍 بخصوص حجزي رقم '+(l.rec.id||''))};acts.appendChild(w);
      var x=el('button','btn ghost full','إغلاق');x.type='button';x.onclick=close;acts.appendChild(x)}
    var st;car.addEventListener('scroll',function(){clearTimeout(st);st=setTimeout(function(){
      var n=Math.round(Math.abs(car.scrollLeft)/slideW());n=Math.max(0,Math.min(list.length-1,n));if(n!==idx){idx=n;paint()}},90)});
    paint();
    if(idx>0)setTimeout(function(){car.scrollLeft=-idx*slideW()},60)})}
"""
s = s[:i] + banner + s[j:]
# remove the old showLastCard definition (first one)
a = s.index("function showLastCard(last){\n  sheet2(")
b = s.index("function canSwitch")
# the old showLastCard sits before the switch fragment marker; find its end = start of the '/* ----- زبونة حجزت' comment
b = s.index("/* ----- زبونة حجزت", a)
s = s[:a] + s[b:]

# 4) done screen buttons
rep('<button type="button" class="btn ghost" id="switchsham"',
    '<button type="button" class="btn" id="addnew">إضافة حجز جديد (لقريبة أو صديقة)</button><p class="hint" style="text-align:center;margin:-2px 0 6px">لكل حجز رقم واتساب مختلف، فلا يمكن تكرار الحجز لنفس الرقم.</p><button type="button" class="btn ghost" id="mycards" style="display:none">بطاقات حجوزاتي المحفوظة</button><button type="button" class="btn ghost" id="switchsham"')
rep("var ssb=$('switchsham');",
    "$('addnew').onclick=function(){clearDraft();location.reload()};var mc=$('mycards'),sl2=savedList();if(mc){mc.style.display=sl2.length>1?'':'none';mc.textContent='بطاقات حجوزاتي المحفوظة ('+sl2.length+')';mc.onclick=function(){showCards(savedList(),0)}};var ssb=$('switchsham');")
# 5) phone note
rep('<p class="hint ok" id="phok"', '<p class="hint" id="phnote" style="display:none">لكل حجز رقم واتساب مختلف. لحجز قريبة أو صديقة استخدمي رقمها.</p><p class="hint ok" id="phok"')

css = """.cardcar{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:12px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.cardcar::-webkit-scrollbar{display:none}
.cslide{flex:0 0 100%;scroll-snap-align:center;text-align:center}
.cslide .cardimg{max-height:52vh;width:auto;margin:6px auto}
.cname{font-size:13px;color:var(--muted);margin-bottom:4px}
.cardcnt{text-align:center;font-size:13px;color:var(--bronze-d);font-weight:700;min-height:18px}
.cardacts{display:flex;flex-direction:column;gap:8px;margin-top:8px}
"""
rep(".hint.ok{", css + ".hint.ok{")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('cards ok')
