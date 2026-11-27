s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-polish.html', 'w', encoding='utf8').write(s)
f = open('fs_customer.js', encoding='utf8').read()
open('fs_customer.before-polish.js', 'w', encoding='utf8').write(f)


def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)


# ================================================================ CSS
rep(".cathint{", r"""/* ===== تحسينات: الهاتف، الدفع، الوصل، بطاقة الحجز، واتساب ===== */
.hint.ok{color:#2f6a3a;font-weight:700}
.walbox{margin:12px 0 0}
.walrow{display:flex;align-items:center;justify-content:space-between;gap:8px;background:#fff;border:1.5px solid var(--line);border-radius:12px;padding:8px 12px;margin-top:6px}
.walrow span{color:var(--muted);font-size:13px}.walrow b{display:block;font:700 15.5px Cairo,sans-serif;direction:ltr;text-align:right}
.walrow button{flex:none;font:inherit;font-size:13px;color:var(--brown);background:#f3e6d2;border:0;border-radius:10px;padding:6px 12px;cursor:pointer}
.appnote{margin:10px 0 0;padding:10px 12px;background:#f3f7ec;border:1.5px solid #cbdab6;border-radius:12px;font-size:13.5px;color:#3f5a35;line-height:1.7}
.qrbtn button{font:inherit;font-size:13.5px;color:var(--brown);background:#fff;border:1.5px solid var(--line);border-radius:10px;padding:7px 16px;cursor:pointer}
.rprev2{margin-top:10px;padding:12px;border:1.5px solid #cbdab6;border-radius:14px;background:#f3f7ec;text-align:center}
.rprev2 .rok{font:700 15px Cairo,sans-serif;color:#2f6a3a;margin-bottom:8px}
.rprev2 .rimg2{display:block;max-width:100%;max-height:200px;margin:0 auto;border-radius:10px;border:1px solid #cfd9c0;cursor:zoom-in}
.rprev2 .pdf{display:inline-grid;place-items:center;width:64px;height:64px;border-radius:12px;background:#fff;border:1px solid #cfd9c0;font-weight:700}
.rprev2 .rmeta{margin-top:6px;font-size:12.5px;color:var(--muted);direction:ltr}
.rprev2 .racts{display:flex;gap:8px;justify-content:center;margin-top:10px}
.rprev2 .racts button{font:inherit;font-size:14px;border-radius:10px;padding:8px 16px;cursor:pointer;border:1.5px solid var(--line);background:#fff;color:var(--brown)}
.rprev2 .racts .no{color:var(--err);border-color:#e8c5bd}
.wa-fab{position:fixed;inset-inline-start:12px;bottom:150px;z-index:8;display:flex;align-items:center;gap:6px;background:#25a15a;color:#fff;border:0;border-radius:999px;padding:10px 14px 10px 12px;font:700 14px Cairo,sans-serif;box-shadow:0 10px 22px rgba(20,100,55,.4);cursor:pointer}
.wa-fab svg{width:22px;height:22px;fill:#fff}
body.fin .wa-fab,body.cat .wa-fab{bottom:20px}
.wabtn{display:inline-flex;align-items:center;justify-content:center;gap:8px;width:100%;margin-top:8px;padding:13px 14px;border-radius:14px;background:linear-gradient(180deg,#34b36a,#25a15a);color:#fff!important;text-decoration:none;font:700 16px Cairo,sans-serif;direction:ltr}
.wabtn svg{width:22px;height:22px;fill:#fff}
.dact{margin-top:16px}
.dact .btn{width:100%;font:700 16px Cairo,sans-serif;color:#fff;background:linear-gradient(180deg,var(--bronze),var(--bronze-d));border:0;border-radius:14px;padding:14px;cursor:pointer}
.lastcard{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 12px;padding:10px 12px;border:1.5px solid #cbdab6;border-radius:14px;background:#f3f7ec;font-size:14px}
.lastcard button{flex:none;font:inherit;font-size:13.5px;border:0;border-radius:10px;padding:7px 12px;background:#2f6a3a;color:#fff;cursor:pointer}
.flash{position:fixed;inset-inline:16px;bottom:170px;z-index:50;max-width:380px;margin:0 auto;text-align:center;background:#2f6a3a;color:#fff;border-radius:12px;padding:10px 14px;font-weight:700;box-shadow:0 10px 24px rgba(0,0,0,.3)}
.cardimg{display:block;max-width:100%;border-radius:14px;margin:10px auto;box-shadow:0 10px 26px rgba(59,42,34,.3)}
.cathint{""")

# ================================================================ HTML
rep('<input id="phone" type="tel" inputmode="tel" autocomplete="tel" dir="ltr" style="text-align:right" placeholder="09XXXXXXXX">',
    '<input id="phone" type="tel" inputmode="numeric" pattern="[0-9]*" autocomplete="tel" dir="ltr" style="text-align:right" placeholder="09XXXXXXXX">')
rep('<p class="hint err" id="pherr" style="display:none">اكتبي رقماً من 10 أرقام يبدأ بـ 09.</p>',
    '<p class="hint err" id="pherr" style="display:none">اكتبي رقماً من 10 أرقام يبدأ بـ 09 (يمكنكِ الكتابة بالأرقام العربية أو الإنجليزية).</p><p class="hint ok" id="phok" style="display:none">✓ رقم صحيح</p>')
rep('<div class="qrbtn"><button type="button" id="qrzoom">تكبير</button><a id="qrdl" href="#" download="jolie-mode-shamcash.png" target="_blank" rel="noopener">تحميل</a></div></div>',
    '<div class="qrbtn"><button type="button" id="qrzoom">تكبير</button><button type="button" id="qrsave">حفظ الرمز في الهاتف</button></div></div>\n        <div id="walbox" class="walbox"></div>\n        <p class="appnote">بعد التحويل من تطبيق شام كاش ارجعي إلى هذه الصفحة وارفعي صورة الوصل. بياناتكِ محفوظة تلقائياً، ولن تضيع إن غادرتِ الصفحة لتفتحي التطبيق.</p>')
rep('<div class="tick">✓</div><h2 id="dtitle">تم حجز الموعد</h2><p class="dnote" id="dnote"></p>',
    '<div class="tick">✓</div><h2 id="dtitle">تم حجز الموعد</h2><p class="dnote" id="dnote"></p>\n    <div class="dact"><button type="button" class="btn" id="savecard">حفظ بطاقة الحجز كصورة</button><button type="button" class="wabtn" id="done-wa" style="border:0;cursor:pointer">تواصلي معنا عبر واتساب</button></div>')
WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9 3 3.4 8.6 3.4 15.5c0 2.4.7 4.7 1.9 6.6L3.2 29l7.1-1.9a12.6 12.6 0 0 0 5.7 1.4C23 28.5 28.6 22.9 28.6 16S23 3 16 3zm0 23.2c-1.8 0-3.5-.5-5-1.4l-.4-.2-4.2 1.1 1.1-4.1-.3-.4a10.4 10.4 0 0 1-1.6-5.6C5.6 9.8 10.2 5.2 16 5.2s10.4 4.6 10.4 10.4S21.800 26.200 16 26.200zm5.700-7.800c-.3-.2-1.900-.9-2.200-1-.3-.1-.5-.2-.7.200-.2.300-.8 1-.9 1.200-.2.200-.3.200-.6.100-.3-.2-1.300-.5-2.500-1.500-.9-.8-1.500-1.800-1.700-2.100-.2-.3 0-.5.100-.6l.5-.5c.1-.2.200-.3.300-.5.100-.2 0-.4 0-.5-.1-.2-.7-1.700-1-2.300-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.100-.8.400-.3.300-1 1-1 2.500s1.100 2.900 1.200 3.100c.2.200 2.100 3.300 5.200 4.500 2.900 1.200 2.900.8 3.500.8.600-.1 1.900-.8 2.100-1.500.3-.7.300-1.400.2-1.500-.1-.2-.3-.3-.6-.4z"/></svg>'
rep('<div class="bar" id="bar">', '<button type="button" class="wa-fab" id="wa-fab" aria-label="تواصلي معنا عبر واتساب">' + WA_SVG + 'واتساب</button>\n<div class="bar" id="bar">')

# ================================================================ JS helpers
rep("var STEPN=['الخدمة','الموعد','بياناتكِ','الدفع'];", r"""var STEPN=['الخدمة','الموعد','بياناتكِ','الدفع'];
var WA_NUMS=[['963966111899','0966 111 899'],['963961110608','0961 110 608']];
function waLink(num,msg){return 'https://wa.me/'+num+'?text='+encodeURIComponent(msg||'مرحباً جولي مود 🤍 أرغب بالاستفسار عن الحجز.')}
function flash(m){var old=document.querySelector('.flash');if(old)old.remove();var f=el('div','flash',m);document.body.appendChild(f);setTimeout(function(){if(f.parentNode)f.remove()},2600)}
function copyText(t,what){
  function ok(){flash('تم نسخ '+what+' ✓')}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(ok,function(){fallback()})}else fallback();
  function fallback(){var a=document.createElement('textarea');a.value=t;a.setAttribute('readonly','');a.style.position='fixed';a.style.opacity='0';document.body.appendChild(a);a.select();try{document.execCommand('copy');ok()}catch(e){flash('تعذّر النسخ، انسخيه يدوياً: '+t)}a.remove()}}
function latinDigits(v){return String(v==null?'':v).replace(/[٠-٩]/g,function(c){return '٠١٢٣٤٥٦٧٨٩'.indexOf(c)}).replace(/[۰-۹]/g,function(c){return '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)})}
function cleanPhone(v){v=latinDigits(v).replace(/[^\d+]/g,'');return v.charAt(0)==='+'?'+'+v.slice(1).replace(/\+/g,''):v.replace(/\+/g,'')}
function sheet2(build){var sh=el('div','shade2'),s=el('div','sheet2');sh.appendChild(s);sh.onclick=function(e){if(e.target===sh)sh.remove()};build(s,function(){sh.remove()});document.body.appendChild(sh)}
function waSheet(msg){
  sheet2(function(s,close){
    s.appendChild(el('h3','','تواصلي مع جولي مود عبر واتساب'));s.appendChild(el('div','hint','اختاري أحد أرقام الصالون، وستفتح المحادثة مباشرة.'));
    WA_NUMS.forEach(function(n){var a=el('a','wabtn');a.href=waLink(n[0],msg);a.target='_blank';a.rel='noopener';a.innerHTML='<svg viewBox="0 0 32 32"><use/></svg>';a.innerHTML='';a.appendChild(document.createTextNode('واتساب · '+n[1]));s.appendChild(a)});
    s.appendChild(el('div','hint','للاتصال الهاتفي: 011 215 2887'));
    var c=el('button','btn full','إغلاق');c.type='button';c.style.marginTop='12px';c.onclick=close;s.appendChild(c)})}
/* ----- حفظ رمز QR في الهاتف ----- */
function saveQr(){
  var url=S.setup&&S.setup.pay&&S.setup.pay.qr;if(!url)return;
  fetch(url).then(function(r){if(!r.ok)throw 0;return r.blob()}).then(function(b){
    var ext=(b.type.split('/')[1]||'png').replace('jpeg','jpg'),file=null;try{file=new File([b],'jolie-mode-shamcash.'+ext,{type:b.type||'image/png'})}catch(e){}
    if(file&&navigator.canShare&&navigator.canShare({files:[file]})){return navigator.share({files:[file],title:'رمز شام كاش'}).catch(function(){})}
    var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='jolie-mode-shamcash.'+ext;document.body.appendChild(a);a.click();setTimeout(function(){a.remove()},500);flash('تم حفظ الرمز ✓')
  }).catch(function(){window.open(url,'_blank');flash('اضغطي مطولاً على الصورة ثم «حفظ الصورة»')})}
/* ----- بيانات المحفظة القابلة للنسخ ----- */
function renderWallet(){
  var box=$('walbox');if(!box)return;var pc=(S.setup&&S.setup.pay)||{};box.innerHTML='';if(S.pay!=='sham'||!S.service)return;
  var rows=[];if(pc.shamAccount)rows.push(['رقم الحساب',pc.shamAccount,pc.shamAccount,'رقم الحساب']);if(pc.shamName)rows.push(['اسم صاحب الحساب',pc.shamName,pc.shamName,'الاسم']);
  var lab=payChosenLabel(),num=String(lab).replace(/[^\d.]/g,'');if(num&&payChosen())rows.push(['المبلغ المطلوب تحويله',lab,num,'المبلغ']);
  rows.forEach(function(r){var d=el('div','walrow'),l=el('div');l.appendChild(el('span','',r[0]));l.appendChild(el('b','',r[1]));d.appendChild(l);var b=el('button','','نسخ');b.type='button';b.onclick=function(){copyText(r[2],r[3])};d.appendChild(b);box.appendChild(d)})}
/* ----- بطاقة الحجز كصورة ----- */
function wrapText(ctx,text,maxW){var words=String(text).split(' '),lines=[],cur='';words.forEach(function(w){var t=cur?cur+' '+w:w;if(ctx.measureText(t).width>maxW&&cur){lines.push(cur);cur=w}else cur=t});if(cur)lines.push(cur);return lines}
function cardCanvas(last){
  return (document.fonts&&document.fonts.load?Promise.all([document.fonts.load('700 40px Cairo'),document.fonts.load('400 30px Tajawal')]).catch(function(){}):Promise.resolve()).then(function(){
    var r=last.rec,W=1080,H=1500,c=document.createElement('canvas');c.width=W;c.height=H;var g=c.getContext('2d');
    var bg=g.createLinearGradient(0,0,0,H);bg.addColorStop(0,'#fffaf1');bg.addColorStop(1,'#f2e8d8');g.fillStyle=bg;g.fillRect(0,0,W,H);
    g.strokeStyle='#a87b4f';g.lineWidth=6;g.strokeRect(34,34,W-68,H-68);g.strokeStyle='#e0c9a0';g.lineWidth=2;g.strokeRect(50,50,W-100,H-100);
    var lg=document.querySelector('.hero .logo');if(lg&&lg.complete&&lg.naturalWidth){g.save();g.beginPath();g.arc(W/2,190,100,0,Math.PI*2);g.fillStyle='#fff';g.fill();g.clip();g.drawImage(lg,W/2-100,90,200,200);g.restore();g.beginPath();g.arc(W/2,190,100,0,Math.PI*2);g.strokeStyle='#a87b4f';g.lineWidth=5;g.stroke()}
    g.direction='rtl';g.textAlign='center';g.fillStyle='#3b2a22';g.font='700 66px Cairo,Tajawal,sans-serif';g.fillText('بطاقة حجز',W/2,380);
    g.font='400 34px Tajawal,Cairo,sans-serif';g.fillStyle='#7d6a5d';g.fillText('صالون جولي مود · دمشق',W/2,432);
    var y=500,R=W-110,L=110;
    function row(label,val,big){g.textAlign='right';g.font='400 30px Tajawal,Cairo,sans-serif';g.fillStyle='#8a6239';g.fillText(label,R,y);y+=46;g.font=(big?'700 44px':'700 38px')+' Cairo,Tajawal,sans-serif';g.fillStyle='#3b2a22';
      wrapText(g,val,R-L).forEach(function(ln){g.fillText(ln,R,y);y+=big?58:52});y+=14;g.strokeStyle='#eadfca';g.lineWidth=2;g.beginPath();g.moveTo(L,y-8);g.lineTo(R,y-8);g.stroke();y+=22}
    row('الاسم',last.name||'');row('الخدمة',r.service||'');
    if(r.date2){row('الموعد الأول',longDate(r.date)+' · '+t12(r.time));row('الموعد الثاني',longDate(r.date2)+' · '+t12(r.time2))}else row('الموعد',longDate(r.date)+' · '+t12(r.time));
    row(r.payAmount?'المبلغ المحوَّل':'دفعة التثبيت',withCur(r.payAmount||r.deposit||r.price));
    row('الحالة',(r.status||'')+(last.pay==='cash'?' · الدفع بالحضور':''));
    g.textAlign='center';g.direction='ltr';g.font='400 30px Tajawal,Cairo,sans-serif';g.fillStyle='#8a6239';g.fillText('BOOKING NO.',W/2,y+10);
    g.font='700 78px Cairo,sans-serif';g.fillStyle='#3b2a22';g.fillText(r.id||'',W/2,y+100);
    g.direction='rtl';g.font='400 29px Tajawal,Cairo,sans-serif';g.fillStyle='#7d6a5d';g.fillText('لتعديل الموعد أو إلغائه تواصلي معنا: 011 215 2887 · 0966 111 899 · 0961 110 608',W/2,H-100);
    return c})}
function saveCardImage(last){
  return cardCanvas(last).then(function(c){return new Promise(function(res){c.toBlob(function(b){
    var file=null;try{file=new File([b],'jolie-mode-booking-'+(last.rec.id||'card')+'.png',{type:'image/png'})}catch(e){}
    if(file&&navigator.canShare&&navigator.canShare({files:[file]})){navigator.share({files:[file],title:'بطاقة حجز جولي مود'}).catch(function(){});return res()}
    var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='jolie-mode-booking-'+(last.rec.id||'card')+'.png';document.body.appendChild(a);a.click();setTimeout(function(){a.remove()},500);flash('تم حفظ البطاقة ✓');res()},'image/png')})})}
function showLastCard(last){
  sheet2(function(s,close){
    s.appendChild(el('h3','','بطاقة حجزكِ'));var img=el('img','cardimg');img.alt='بطاقة الحجز';s.appendChild(img);
    cardCanvas(last).then(function(c){img.src=c.toDataURL('image/png')});
    var sv=el('button','btn full','حفظ البطاقة كصورة');sv.type='button';sv.style.marginTop='10px';sv.onclick=function(){saveCardImage(last)};s.appendChild(sv);
    var w=el('button','wabtn','تواصلي معنا عبر واتساب');w.type='button';w.style.border='0';w.onclick=function(){close();waSheet('مرحباً جولي مود 🤍 بخصوص حجزي رقم '+(last.rec.id||''))};s.appendChild(w);
    var x=el('button','btn ghost full','إغلاق');x.type='button';x.style.marginTop='8px';x.onclick=close;s.appendChild(x)})}
function lastBooking(){try{var l=JSON.parse(localStorage.getItem('jm_last')||'null');return l&&l.rec&&Date.now()-l.at<45*86400000?l:null}catch(e){return null}}
function renderLastBanner(){
  var old=document.getElementById('lastcard');if(old)old.remove();var l=lastBooking();if(!l||S.doneFlag||!WIZ)return;
  var d=el('div','lastcard');d.id='lastcard';d.appendChild(el('span','','لديكِ بطاقة حجز محفوظة: '+(l.rec.id||'')+' · '+longDate(l.rec.date)));var b=el('button','','عرض البطاقة');b.type='button';b.onclick=function(){showLastCard(l)};d.appendChild(b);
  var s1=$('s1'),h2=s1.querySelector('h2');s1.insertBefore(d,h2.nextSibling)}""")

# ================================================================ phone input behaviour
rep("function phoneChanged(){\n  clearTimeout(lt);var p=normPhone($('phone').value);",
    "function phoneChanged(){\n  var ph=$('phone'),c=cleanPhone(ph.value);if(c!==ph.value)ph.value=c;\n  var ok=!!normPhone(c);$('pherr').style.display='none';$('phok').style.display=ok?'block':'none';\n  if(!ok&&c.replace(/\\D/g,'').length>=10)$('pherr').style.display='block';\n  clearTimeout(lt);var p=normPhone($('phone').value);")
rep("$('phone').onblur=function(){var v=$('phone').value.trim();$('pherr').style.display=v&&!normPhone(v)?'block':'none'};",
    "$('phone').onblur=function(){var v=cleanPhone(this.value),n=normPhone(v);if(n){this.value=n;$('pherr').style.display='none';$('phok').style.display='block'}else{$('phok').style.display='none';$('pherr').style.display=v?'block':'none'}update()};\n$('name').onblur=function(){this.value=this.value.replace(/\\s+/g,' ').trim();update()};\n$('txn').addEventListener('input',function(){var v=latinDigits(this.value).replace(/\\s+/g,'');if(v!==this.value)this.value=v});")

# ================================================================ payment: copy / save buttons, draft that survives leaving the page
rep("$('qrzoom').onclick=function(){", "$('qrsave').onclick=saveQr;\n$('qrzoom').onclick=function(){")
rep("$('qrname').textContent=pc.shamName||'';$('qrdl').href=pc.qr;", "$('qrname').textContent=pc.shamName||'';")
rep("  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();", "  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();renderWallet();")

# receipt: preview, success mark, replace
i = s.index("function setReceipt(r){")
j = s.index("function readB64(")
s = s[:i] + r"""function setReceipt(r){
  S.receipt=r;var box=$('rprev');box.innerHTML='';box.className='rprev2';var dz=document.querySelector('label.drop');
  if(r){
    box.appendChild(el('div','rok','✓ تم رفع الوصل بنجاح'));
    if(r.thumb){var i=document.createElement('img');i.src=r.thumb;i.alt='معاينة الوصل';i.className='rimg2';i.onclick=function(){$('lbimg').src=r.thumb;$('lb').style.display='grid'};box.appendChild(i)}else box.appendChild(el('div','pdf','PDF'));
    box.appendChild(el('div','rmeta',r.name+' · '+Math.round(r.data.length*0.75/1024)+' KB'));
    var row=el('div','racts'),rp=el('button','','استبدال الوصل'),x=el('button','no','إزالة');rp.type='button';x.type='button';
    rp.onclick=function(){$('rcpt').click()};x.onclick=function(){setReceipt(null);$('rcpt').value=''};row.appendChild(rp);row.appendChild(x);box.appendChild(row);
  }
  box.style.display=r?'block':'none';if(dz)dz.style.display=r?'none':'';scheduleSave();update();
}
""" + s[j:]
rep("    r.name=f.name;setReceipt(r)}", "    r.name=f.name;setReceipt(r);$('rcpt').value=''}")
rep("readB64(f).then(function(b){setReceipt({name:f.name,mime:'application/pdf',data:b,thumb:''})})", "readB64(f).then(function(b){setReceipt({name:f.name,mime:'application/pdf',data:b,thumb:''});$('rcpt').value=''})")

# draft: remember the step, the amount choice and the receipt
rep("pay:S.pay,txn:$('txn').value,key:S.key,ts:Date.now()}));",
    "pay:S.pay,txn:$('txn').value,key:S.key,step:S.step,pc:S.payChoice,pcu:S.payCustom,rc:(S.receipt&&S.receipt.data&&S.receipt.data.length<450000)?{name:S.receipt.name,mime:S.receipt.mime,data:S.receipt.data}:null,ts:Date.now()}));")
rep("  if(d.pay==='cash'||(d.pay==='sham'&&S.setup.pay&&S.setup.pay.sham))selectPay(d.pay);",
    """  if(d.pc)S.payChoice=d.pc;if(d.pcu)S.payCustom=d.pcu;
  if(d.pay==='cash'||(d.pay==='sham'&&S.setup.pay&&S.setup.pay.sham))selectPay(d.pay);
  if(d.rc&&d.rc.data&&d.pay==='sham'){setReceipt({name:d.rc.name||'receipt',mime:d.rc.mime,data:d.rc.data,thumb:/^image\\//.test(d.rc.mime)?('data:'+d.rc.mime+';base64,'+d.rc.data):''})}""")
rep("  if(normPhone($('phone').value))phoneChanged();\n  update();return true;", "  if(normPhone($('phone').value))phoneChanged();\n  update();\n  if(WIZ&&d.step>1){setStep(Math.min(d.step,maxStep()))}\n  return true;")
# coming back from another app: remind her what to do next
rep("var WA_NUMS=", r"""var hiddenAt=0;
document.addEventListener('visibilitychange',function(){
  if(document.hidden){hiddenAt=Date.now();return}
  if(WIZ&&hiddenAt&&Date.now()-hiddenAt>4000&&S.step===4&&S.pay==='sham'&&!S.receipt&&!S.doneFlag)tip('back','أهلاً بعودتكِ 🤍 ارفعي صورة وصل التحويل لنُكمل حجزكِ.',true)});
var WA_NUMS=""")

# ================================================================ after a booking: remember it, offer the card image, WhatsApp
rep("    S.doneFlag=true;clearDraft();", "    S.doneFlag=true;clearDraft();document.body.classList.add('fin');\n    var lastB={rec:r,name:$('name').value.trim(),phone:$('phone').value,pay:S.pay,at:Date.now()};try{localStorage.setItem('jm_last',JSON.stringify(lastB))}catch(e){}\n    $('savecard').onclick=function(){saveCardImage(lastB)};$('done-wa').onclick=function(){waSheet('مرحباً جولي مود 🤍 بخصوص حجزي رقم '+(r.id||''))};")
rep("$('wz-next').onclick=goNext;", "$('wa-fab').onclick=function(){waSheet()};\n$('wz-next').onclick=goNext;")
rep("renderCats();renderServices();renderDates();renderPay();restoreDraft();update();booted=true;", "renderCats();renderServices();renderDates();renderPay();restoreDraft();renderLastBanner();update();booted=true;")

# WhatsApp next to the salon phone numbers in the "you already have a booking" box
rep('<div class="cts"><a href="tel:+963112152887" dir="ltr">011 215 2887</a><a href="tel:+963966111899" dir="ltr">0966 111 899</a><a href="tel:+963961110608" dir="ltr">0961 110 608</a></div>',
    '<div class="cts"><a href="tel:+963112152887" dir="ltr">011 215 2887</a><a href="tel:+963966111899" dir="ltr">0966 111 899</a><a href="tel:+963961110608" dir="ltr">0961 110 608</a></div><a class="wabtn" href="https://wa.me/963966111899?text=%D9%85%D8%B1%D8%AD%D8%A8%D8%A7%D9%8B%20%D8%AC%D9%88%D9%84%D9%8A%20%D9%85%D9%88%D8%AF%20%F0%9F%A4%8D%20%D8%A3%D8%AD%D8%AA%D8%A7%D8%AC%20%D8%AA%D8%B9%D8%AF%D9%8A%D9%84%20%D8%AD%D8%AC%D8%B2%D9%8A" target="_blank" rel="noopener">واتساب · 0966 111 899</a>')

# the public setup carries the (optional) wallet number
def fs_patch(src):
    a = "shamName:p.shamName||'',cashNote:p.cashNote||''"
    assert a in src
    return src.replace(a, "shamName:p.shamName||'',shamAccount:p.shamAccount||'',cashNote:p.cashNote||''", 1)


s = fs_patch(s)
f = fs_patch(f)
open('fs_customer.js', 'w', encoding='utf8').write(f)
open('Index.src.html', 'w', encoding='utf8').write(s)

# ================================================================ admin: wallet number setting
m = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-polish.html', 'w', encoding='utf8').write(m)
x = "  var nm=field('اسم صاحب حساب شام كاش (اختياري)','text',s.shamName);d.appendChild(nm.w);"
assert x in m
m = m.replace(x, x + "\n  var ac=field('رقم حساب شام كاش (اختياري، يظهر للزبونة مع زر نسخ)','text',s.shamAccount||'',{ltr:true,hint:'رقم المحفظة أو معرّف الحساب إن كان تطبيق شام كاش يقبل التحويل به'});d.appendChild(ac.w);", 1)
x = "doSave(b,{qr:q.i.value,shamName:nm.i.value,"
assert x in m
m = m.replace(x, "doSave(b,{qr:q.i.value,shamName:nm.i.value,shamAccount:ac.i.value,", 1)
open('Admin.src.html', 'w', encoding='utf8').write(m)

a = open('../firebase/admin-adapter.js', encoding='utf8').read()
open('../firebase/admin-adapter.before-polish.js', 'w', encoding='utf8').write(a)
x = "    if (s.shamName != null) pay.shamName = txt('shamName', 80);"
assert x in a
a = a.replace(x, x + "\n    if (s.shamAccount != null) pay.shamAccount = txt('shamAccount', 80);", 1)
x = "return { qr: u, shamName: p.shamName || '',"
assert x in a
a = a.replace(x, "return { qr: u, shamName: p.shamName || '', shamAccount: p.shamAccount || '',", 1)
open('../firebase/admin-adapter.js', 'w', encoding='utf8').write(a)
print('polish ok')
