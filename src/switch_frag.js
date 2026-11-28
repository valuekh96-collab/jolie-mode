/* ----- زبونة حجزت «بالحضور» ثم قررت الدفع عبر شام كاش ----- */
function canSwitch(l){return !!(FS&&l&&l.rec&&l.pay==='cash'&&!l.switched&&S.setup&&S.setup.pay&&S.setup.pay.sham&&/^JM-[A-Z0-9]{6}$/.test(l.rec.id||'')&&(l.rec.status||'')!=='ملغي')}
function switchSheet(last){
  var r=last.rec,pc=(S.setup&&S.setup.pay)||{},choice='min',rcp=null,pr=String(r.price||'').replace(/[,\s]/g,'');
  var opts=[['min','دفعة التثبيت فقط',r.deposit]];
  if(/^\d+$/.test(pr)&&String(r.deposit||'').replace(/[,\s]/g,'')!==pr)opts.push(['full','كامل المبلغ',r.price]);
  sheet2(function(s,close){
    s.appendChild(el('h3','','الدفع عبر شام كاش'));
    s.appendChild(el('div','hint','حجزكِ رقم '+(r.id||'')+'. اختاري المبلغ، حوّلي عبر شام كاش، ثم ارفعي صورة الوصل وسنثبّت حجزكِ.'));
    var ob=el('div','swopts');
    opts.forEach(function(o){var b=el('button','swo');b.type='button';b.setAttribute('aria-pressed',o[0]===choice);b.appendChild(el('b','',o[1]));b.appendChild(el('span','',withCur(o[2])));
      b.onclick=function(){choice=o[0];[].forEach.call(ob.children,function(x){x.setAttribute('aria-pressed',x===b)})};ob.appendChild(b)});
    s.appendChild(ob);
    if(pc.qr){var im=el('img','swqr');im.src=pc.qr;im.alt='رمز شام كاش';s.appendChild(im)}
    var wl=el('div','swwal');
    [['معرّف الدفع',pc.shamAccount],['اسم صاحب الحساب',pc.shamName]].forEach(function(x){if(!x[1])return;var d=el('div','walrow'),l=el('div');l.appendChild(el('span','',x[0]));l.appendChild(el('b','',x[1]));d.appendChild(l);var c=el('button','','نسخ');c.type='button';c.onclick=function(){copyText(x[1],x[0])};d.appendChild(c);wl.appendChild(d)});
    s.appendChild(wl);
    var fi=document.createElement('input');fi.type='file';fi.accept='image/jpeg,image/png,image/webp,application/pdf';fi.style.display='none';s.appendChild(fi);
    var pick=el('button','btn ghost full','اختاري صورة الوصل');pick.type='button';pick.style.marginTop='10px';pick.onclick=function(){fi.click()};s.appendChild(pick);
    var msg=el('div','hint');s.appendChild(msg);
    var go=el('button','btn full','إرسال الوصل');go.type='button';go.disabled=true;go.style.marginTop='10px';s.appendChild(go);
    var x=el('button','btn ghost full','إغلاق');x.type='button';x.style.marginTop='8px';x.onclick=close;s.appendChild(x);
    fi.onchange=function(){
      var f=fi.files&&fi.files[0];if(!f)return;msg.className='hint';
      function ok(o){rcp=o;msg.className='hint ok';msg.textContent='✓ تم اختيار الوصل: '+f.name;go.disabled=false;pick.classList.remove('ping2')}
      function err(t){msg.className='hint err';msg.textContent=t}
      if(!/^(image\/(jpeg|png|webp)|application\/pdf)$/.test(f.type)){err('اختاري صورة JPG أو PNG أو ملف PDF.');return}
      if(f.type==='application/pdf'){if(f.size>300*1024){err('ملف PDF كبير. ارفعي لقطة شاشة للوصل.');return}readB64(f).then(function(b){ok({mime:'application/pdf',data:b})});return}
      shrinkImage(f).then(function(o){if(o.data.length>440000){err('الصورة كبيرة جداً، التقطي لقطة شاشة للوصل.');return}ok({mime:o.mime,data:o.data})}).catch(function(){err('تعذّرت قراءة الصورة. جرّبي أخرى.')})};
    go.onclick=function(){
      if(!rcp)return;go.disabled=true;go.textContent='جارٍ الإرسال…';
      var o=opts.filter(function(q){return q[0]===choice})[0],amount=String(o[2]);
      var writes=[{update:{name:fsDoc('switches/'+r.id),fields:{code:fsStr(r.id),payChoice:fsStr(choice),payAmount:fsStr(amount)}}},
        {update:{name:fsDoc('receipts/'+r.id),fields:{code:fsStr(r.id),mime:fsStr(rcp.mime),data:fsStr(rcp.data)}}}];
      fsPost(fsDoc('').replace(/\/$/,'')+':commit',{writes:writes}).then(function(){
        last.switched=1;try{localStorage.setItem('jm_last',JSON.stringify(last))}catch(e){}
        close();var sb=$('switchsham');if(sb)sb.style.display='none';
        if($('dtitle')&&document.body.classList.contains('fin')){$('dtitle').textContent='تم استلام وصلكِ';$('dnote').textContent='سنراجع وصل الدفع ونرسل لكِ رسالة تأكيد على واتساب 🤍';$('r-m').textContent='شام كاش · قيد المراجعة'}
        renderLastBanner();flash('تم إرسال الوصل ✓ سنؤكد حجزكِ قريباً')},function(e){
        go.disabled=false;go.textContent='إرسال الوصل';msg.className='hint err';
        msg.textContent=(e&&e.net)?'تعذّر الاتصال. تأكدي من الإنترنت وأعيدي المحاولة.':'تعذّر الإرسال، ربما تغيّر حجزكِ أو أُرسل الطلب سابقاً. تواصلي معنا عبر واتساب.'})};
    pick.classList.add('ping2')})}
