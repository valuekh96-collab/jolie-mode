/* ---------- الاتصال بـ Firestore عبر REST (بلا مكتبات) ---------- */
var FS=window.JM_FS||null;
function fsDoc(p){return 'projects/'+FS.projectId+'/databases/(default)/documents/'+p}
function fsPost(path,body){
  var url=(FS.emulator?'http://127.0.0.1:8080/v1/':'https://firestore.googleapis.com/v1/')+path+(path.indexOf('?')<0?'?':'&')+'key='+encodeURIComponent(FS.apiKey);
  return new Promise(function(resolve,reject){var n=0,unknown=false;
    function go(){n++;var ctl=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ctl)ctl.abort()},25000);
      fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:ctl?ctl.signal:undefined}).then(function(r){
        clearTimeout(tm);return r.text().then(function(t){var j=null;try{j=JSON.parse(t)}catch(e){}
          if(r.ok)return resolve(j);
          if((r.status>=500||r.status===429)&&n<3)return setTimeout(go,700*n);
          var e=new Error((j&&j.error&&j.error.message)||('HTTP '+r.status));e.status=r.status;e.afterUnknown=unknown;reject(e)})
      }).catch(function(err){clearTimeout(tm);if(err&&err.status)return reject(err);unknown=true;if(n<3)return setTimeout(go,900*n);var e=new Error('net');e.net=true;reject(e)})}
    go()})}
function fsVal(v){if(!v)return null;
  if('stringValue' in v)return v.stringValue;if('integerValue' in v)return Number(v.integerValue);if('doubleValue' in v)return v.doubleValue;
  if('booleanValue' in v)return v.booleanValue;if('timestampValue' in v)return v.timestampValue;if('nullValue' in v)return null;
  if('mapValue' in v)return fsObj(v.mapValue.fields);if('arrayValue' in v)return (v.arrayValue.values||[]).map(fsVal);return null}
function fsObj(f){var o={};for(var k in (f||{}))o[k]=fsVal(f[k]);return o}
function fsStr(s){return {stringValue:String(s)}}
function dmDate(ms){return new Date(ms+3*3600000).toISOString().slice(0,10)}
function dmStamp(ms){return new Date(ms+3*3600000).toISOString().slice(0,19).replace('T',' ')}
function fsQr(raw){var u=String(raw||'').trim();if(!u)return '';
  var m=u.match(/drive\.google\.com\/file\/d\/([\w-]{10,})/)||u.match(/[?&]id=([\w-]{10,})/);
  if(m&&/drive\.google\.com|docs\.google\.com/.test(u))return 'https://lh3.googleusercontent.com/d/'+m[1];
  return /^https:\/\//.test(u)?u:''}
function fsSetup(){
  return fsPost(fsDoc('').replace(/\/$/,'')+':batchGet',{documents:[fsDoc('config/public')]}).then(function(arr){
    var f=arr&&arr[0];if(!f||!f.found)throw new Error('لم تُهيَّأ الخدمات بعد.');
    var c=fsObj(f.found.fields),now=Date.parse(f.readTime)||Date.now(),h=c.hours||{},p=c.pay||{},sv=c.services||{};
    var list=Object.keys(sv).map(function(id){var s=sv[id];return {id:id,name:s.name,category:s.category,price:s.price||0,priceHi:s.priceHi||0,offer:s.offer||0,offerHi:s.offerHi||0,
      from:!!s.from,note:s.note||'',deposit:s.deposit||0,depFull:!!s.depFull,cur:s.cur||'',duration:0,available:s.available!==false,order:s.order||0}})
      .filter(function(s){return s.available}).sort(function(a,b){return a.order-b.order});
    var today=dmDate(now),qr=fsQr(p.qr);
    return {today:today,lastDate:dmDate(now+(h.daysAhead||400)*86400000),open:h.open||'09:30',close:h.close||'19:30',step:h.step||30,services:list,now:now,
      offerFrom:c.offerFrom||0,offerEnd:c.offerTo||0,pay:{sham:!!qr,qr:qr,shamName:p.shamName||'',shamAccount:p.shamAccount||'',cashFrom:p.cashFrom||'',cashTo:p.cashTo||'',cashNote:p.cashNote||'',depPct:p.depPct==null?30:p.depPct,maxMB:.3}}})}
/* نصوص السعر والعربون: نفس قاعدة الخادم القديم */
function fsCur(s){return s.cur==='$'?'$':''}
function fsPrice(s,on){var u=on&&s.offer>0,lo=u?s.offer:s.price,hi=u?s.offerHi:s.priceHi;return (s.from?'ابتداءً من ':'')+(hi&&hi>lo?lo+'–'+hi:String(lo))+fsCur(s)}
function fsDep(s,on){
  if(s.deposit>0)return String(s.deposit)+fsCur(s);
  var P=S.setup&&S.setup.pay&&S.setup.pay.depPct;P=(P==null||isNaN(Number(P)))?30:Number(P);
  if(s.depFull||!(P>0&&P<100))return fsPrice(s,on);
  var u=on&&s.offer>0,lo=u?s.offer:s.price,hi=u?s.offerHi:s.priceHi,rd=function(n){return s.cur==='$'?Math.round(n):Math.round(n/10)*10};
  var a=rd(lo*P/100),b=hi&&hi>lo?rd(hi*P/100):0;
  return (s.from?'ابتداءً من ':'')+(b>a?a+'–'+b:String(a))+fsCur(s)}
/* جمع خدمتين: مجموع لكل عملة، ويُجمع النص بـ « + » */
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
function fsPayInfo(parts,on){var gp=fsSum(parts,on,fsNum),gd=fsSum(parts,on,fsDepNum),k=Object.keys(gd);if(k.length!==1)return null;var p=gp[k[0]],q=gd[k[0]];
  var exact=!p.from&&p.hi<=p.lo&&!q.from&&q.hi<=q.lo;return {k:k[0],min:q.lo,tot:exact?p.lo:null}}
function fsExact(parts,on){var gp=fsSum(parts,on,fsNum),gd=fsSum(parts,on,fsDepNum),k=Object.keys(gd);if(k.length!==1)return null;var p=gp[k[0]],q=gd[k[0]];
  if(p.from||p.hi>p.lo||q.from||q.hi>q.lo)return null;return {k:k[0],tot:p.lo,min:q.lo}}
function comboName(parts){
  var names=parts.map(function(p){return p.name}),g=names.map(function(n){var q=n.split(' | ');return q.length>1?q[0]:null});
  if(names.length===2&&g[0]&&g[0]===g[1])return g[0]+' ('+names[0].split(' | ')[1]+' + '+names[1].split(' | ')[1]+')';
  return names.join(' + ')}
function fsCode(){var A='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',b=new Uint8Array(6);(window.crypto||window.msCrypto).getRandomValues(b);var s='JM-';for(var i=0;i<6;i++)s+=A[b[i]%A.length];return s}
function fsPend(v){try{if(v===undefined)return JSON.parse(localStorage.getItem('jm_pend')||'null');if(v===null)localStorage.removeItem('jm_pend');else localStorage.setItem('jm_pend',JSON.stringify(v))}catch(e){return null}}
function fsBook(d){
  var phone=normPhone(d.phone),name=String(d.name||'').trim().replace(/\s+/g,' '),note=String(d.note||'').trim(),txn=String(d.txn||'').trim().replace(/\s+/g,' ').slice(0,60);
  var ids=(d.serviceIds&&d.serviceIds.length?d.serviceIds:[d.serviceId]),all=(S.setup&&S.setup.services||[]);
  var parts=ids.map(function(id){return all.filter(function(x){return x.id===id})[0]});
  function bad(m){return Promise.reject(new Error(m))}
  if(parts.length>2||parts.some(function(p){return !p})||(parts.length===2&&parts[0].id===parts[1].id))return bad('هذه الخدمة لم تعد متاحة. حدّثي الصفحة.');
  var svc=parts[0],svc2=parts[1]||null;
  var date2=svc2&&d.date2?String(d.date2):'',time2=svc2&&d.date2?String(d.time2||''):'';
  if(date2&&(!/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(date2)||!/^[0-9]{2}:[0-5][0-9]$/.test(time2)))return bad('اختاري موعد الخدمة الثانية.');
  var pcf=(S.setup&&S.setup.pay)||{};
  if(d.pay==='cash'){var cf=pcf.cashFrom||'',ct=pcf.cashTo||'';
    if(cf&&(String(d.date)<cf||(date2&&date2<cf)))return bad('موعدكِ يسبق أول يوم لتثبيت الحجز في الصالون. اختاري شام كاش أو موعداً بعد ذلك.');
    if(ct&&S.setup&&S.setup.today>ct)return bad('انتهت أيام تثبيت الحجز في الصالون. اختاري شام كاش.')}
  if(!phone)return bad('اكتبي رقم واتساب صحيحاً.');
  if(!/^[ء-يٱ-ۓً-ْـ ]+$/.test(name))return bad('اكتبي اسمكِ بالأحرف العربية فقط.');
  if(name.length<2||name.length>80)return bad('اكتبي اسمكِ (حرفان على الأقل).');
  if(note.length>400)return bad('الملاحظات طويلة. اختصريها قليلاً.');
  if(d.pay!=='cash'&&d.pay!=='sham')return bad('اختاري طريقة الدفع.');
  if(d.pay==='sham'&&!(d.receipt&&d.receipt.data&&d.receipt.data.length>100))return bad('ارفعي صورة وصل الدفع أولاً.');
  if(d.pay==='sham'&&d.receipt.data.length>450000)return bad('حجم الوصل كبير. ارفعي صورة أصغر أو لقطة شاشة.');
  var now=Date.now()+(S.skew||0),on=S.offerEnd>0&&now>=S.offerFrom&&now<S.offerEnd;
  var pend=fsPend(),code=(pend&&pend.phone===phone&&pend.key===d.key)?pend.code:fsCode();
  var price=fsComboPrice(parts,on),dep=fsComboDep(parts,on),status=d.pay==='sham'?'بانتظار التأكيد':'بانتظار الحضور';
  /* كم ستحوّل: العربون (الحد الأدنى)، أو كامل المبلغ، أو مبلغ بينهما. لا ينزل عن العربون أبداً */
  var choice='min',payAmount='';
  if(d.pay==='sham'){var ei=fsPayInfo(parts,on);payAmount=dep;
    if(d.payChoice==='full'&&ei&&ei.tot!=null&&ei.tot>ei.min){choice='full';payAmount=price}
    else if(d.payChoice==='custom'){var n=Math.round(Number(d.payCustom));
      if(!ei||isNaN(n)||n<ei.min||(ei.tot!=null&&n>ei.tot))return bad('المبلغ لا يقل عن '+(ei?ei.min:'العربون')+(ei&&ei.tot!=null?' ولا يزيد عن '+ei.tot:'')+'.');
      if(ei.tot!=null&&n===ei.tot&&ei.tot>ei.min){choice='full';payAmount=price}else if(ei.tot!=null&&n===ei.min){choice='min';payAmount=dep}else{choice='custom';payAmount=String(n)+(ei.k==='$'?'$':'')}}
    else if(ei&&ei.tot==null){choice='custom';payAmount=String(ei.min)+(ei.k==='$'?'$':'')}}   /* خدمة بسعر غير ثابت: العربون هو الحد الأدنى كرقم */
  var rec={id:code,date:d.date,time:d.time,service:comboName(parts),date2:date2,time2:time2,duration:0,price:price,deposit:dep,payAmount:payAmount,payChoice:choice,pay:d.pay,status:status};
  fsPend({phone:phone,code:code,key:d.key,rec:rec,unknown:!!(pend&&pend.phone===phone&&pend.key===d.key&&pend.unknown),ts:Date.now()});
  var fields={code:fsStr(code),phone:fsStr(phone),name:fsStr(name),note:fsStr(note),serviceId:fsStr(svc.id),serviceName:fsStr(svc.name),serviceId2:fsStr(svc2?svc2.id:''),serviceName2:fsStr(svc2?svc2.name:''),date2:fsStr(date2),time2:fsStr(time2),date:fsStr(d.date),time:fsStr(d.time),
    price:fsStr(price),deposit:fsStr(dep),pay:fsStr(d.pay),payChoice:fsStr(choice),payAmount:fsStr(payAmount),txn:fsStr(txn),status:fsStr(status),reg:fsStr(dmStamp(now))};
  var writes=[{update:{name:fsDoc('bookings/'+code),fields:fields},updateTransforms:[{fieldPath:'createdAt',setToServerValue:'REQUEST_TIME'}]},
    {update:{name:fsDoc('active/'+phone),fields:{code:fsStr(code)}}}];   // قفل «حجز واحد لكل رقم»
  if(d.pay==='sham')writes.push({update:{name:fsDoc('receipts/'+code),fields:{code:fsStr(code),mime:fsStr(d.receipt.mime),data:fsStr(d.receipt.data)}}});
  return fsPost(fsDoc('').replace(/\/$/,'')+':commit',{writes:writes}).then(function(){fsPend(null);return rec},function(e){
    var p=fsPend();
    if(e.net){if(p){p.unknown=true;fsPend(p)}throw new Error('تعذّر الاتصال. تأكدي من الإنترنت وأعيدي الضغط، لن يتكرر حجزكِ.')}
    if(e.status===403||e.status===409){
      if(e.afterUnknown||(p&&p.unknown&&p.phone===phone&&p.code===code)){fsPend(null);return rec}   // الطلب السابق نجح غالباً قبل انقطاع الرد
      fsPend(null);throw new Error('هذا الرقم لديه موعد محجوز مسبقاً. للتعديل أو الإلغاء تواصلي مع الصالون.')}
    throw new Error('تعذّر إرسال الطلب. حاولي مجدداً.')})}
function fsCall(fn,a){
  if(fn==='getSetup')return fsSetup();
  if(fn==='bookAppointment')return fsBook(a[0]);
  if(fn==='findMyBooking')return Promise.resolve(null);
  return Promise.reject(new Error('طلب غير معروف.'))}
