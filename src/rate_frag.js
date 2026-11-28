/* ----- تقييم تجربة الحجز ----- */
var RL=['','مؤسف 😞','يحتاج تحسيناً 😕','جيدة 🙂','جميلة 😊','رائعة! 🤩'];
function initRate(id){
  var box=$('rate');if(!box||!FS||!/^JM-[A-Z0-9]{6}$/.test(id||''))return;
  var key='jm_fb_'+id,done=false;try{done=!!localStorage.getItem(key)}catch(e){}
  box.style.display='';var st=$('stars'),lb=$('rlabel'),tx=$('rtext'),sd=$('rsend'),val=0;
  st.innerHTML='';
  function thanks(){st.style.display='none';tx.style.display='none';sd.style.display='none';lb.textContent='';box.classList.add('done');
    var h=box.querySelector('h4'),p=box.querySelector('.rsub');if(h)h.textContent='شكراً لتقييمكِ 🤍';if(p)p.textContent='رأيكِ يهمنا ويساعدنا لنكون أفضل دائماً.'}
  if(done){thanks();return}
  for(var i=1;i<=5;i++)(function(i){var b=el('button','','★');b.type='button';b.setAttribute('role','radio');b.setAttribute('aria-label',i+' من 5');
    b.onclick=function(){val=i;[].forEach.call(st.children,function(x,k){x.classList.toggle('on',k<i)});b.classList.remove('pop');void b.offsetWidth;b.classList.add('pop');
      lb.textContent=RL[i];tx.style.display='block';sd.style.display='block'};st.appendChild(b)})(i);
  sd.onclick=function(){
    if(!val)return;sd.disabled=true;sd.textContent='جارٍ الإرسال…';
    var w=[{update:{name:fsDoc('feedback/'+id),fields:{code:fsStr(id),stars:{integerValue:String(val)},comment:fsStr(tx.value.trim().slice(0,400))}},updateTransforms:[{fieldPath:'createdAt',setToServerValue:'REQUEST_TIME'}]}];
    fsPost(fsDoc('').replace(/\/$/,'')+':commit',{writes:w}).then(function(){try{localStorage.setItem(key,String(val))}catch(e){}thanks()},function(){sd.disabled=false;sd.textContent='إرسال تقييمي';lb.textContent='تعذّر الإرسال، حاولي مجدداً'})}}
