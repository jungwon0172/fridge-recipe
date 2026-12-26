(function(){
'use strict';
var box=K.fridge(),lim=12,st,ready=[],res=[];
function save(){S.set('box',box)}
function set(n,on){if(on)box[n]=box[n]||{};else delete box[n];save();lim=12;draw()}
st=K.bar(function(){lim=12;results()});
function urg(n){var l=K.left(n,box[n]);return l==null?(K.IX[n]&&K.IX[n].d?K.IX[n].d+50:999):l}
function mine(){
var ns=Object.keys(box).sort(function(a,b){return(box[b].f||0)-(box[a].f||0)||urg(a)-urg(b)});$('#mine').hidden=!ns.length;$('#match-count-num').textContent=ns.length;
$('#mine-list').innerHTML=ns.map(function(n){var o=box[n],l=K.left(n,o),t=l==null?(K.IX[n]?(K.IX[n].d?'보통 '+K.IX[n].d+'일 안팎':'오래 두고 쓰는 재료'):'레시피에 없는 재료'):l<0?'기간이 지났어요. 상태를 확인하세요':l<=2?'빨리 써야 해요 ('+l+'일 남음)':l+'일쯤 남았어요';
return'<li data-n="'+esc(n)+'">'+K.icon(n)+'<b>'+esc(n)+'<span class="left'+(l!=null&&l<=2?' urgent':'')+'">'+t+'</span></b><label class="dt"><span class="vh">'+esc(n)+' 산 날짜</span><input type="date" max="'+today()+'" value="'+esc(o.d||'')+'"></label><button type="button" class="btn sm fst" aria-pressed="'+!!o.f+'">먼저</button><button type="button" class="x" aria-label="'+esc(n)+' 빼기">×</button></li>'}).join('')}
function calc(){var h=K.has(),any=Object.keys(box).length,must=Object.keys(box).filter(function(n){return box[n].f});
var all=RECIPES.map(function(r){return K.match(r,h)});
ready=any?all.filter(function(x){return!x.miss.length&&x.use.length}):[];
var u=function(x){return x.use.reduce(function(s,n){var l=K.left(n,box[n]);return s+(l!=null&&l<=3?1:0)},0)};
return all.filter(function(x){return(!any||x.use.length)&&(!must.length||must.some(function(n){return x.r.r.concat(x.r.o).indexOf(n)>-1}))}).sort(function(a,b){return any?(a.miss.length-b.miss.length||a.soft.length-b.soft.length||u(b)-u(a)||b.use.length-a.use.length||a.r.m-b.r.m):0})}
function results(){
res=calc().filter(function(x){return(st.c==='all'||x.r.c.indexOf(st.c)>-1)&&K.flt(x.r,st.f)});
var any=Object.keys(box).length,ok=res.filter(function(x){return!x.miss.length}).length;
$('#res-title').textContent=!any?(st.c!=='all'||st.f.length?'조건에 맞는 요리 '+res.length+'개':'이런 요리는 어때요?'):ok?'바로 만들 수 있는 요리 '+ok+'개':'재료를 조금만 더하면 돼요';
$('#results').innerHTML=res.length?'<div class="card-grid">'+res.slice(0,lim).map(function(x){return K.card(x,any)}).join('')+'</div>':'<div class="empty"><p>조건에 맞는 요리가 없어요. 조건을 하나 풀어 보세요.</p></div>';
var m=$('#more-res');m.hidden=res.length<=lim;m.textContent='더 보기 ('+Math.min(lim,res.length)+' / '+res.length+')'}
function onemore(){var h=K.has(),c={},any=Object.keys(box).length;if(any)RECIPES.forEach(function(r){var x=K.match(r,h);if(x.miss.length===1&&x.use.length){(c[x.miss[0]]=c[x.miss[0]]||[]).push(r.t)}});
var a=Object.keys(c).sort(function(p,q){return c[q].length-c[p].length}).slice(0,4);$('#onemore').hidden=!a.length;
$('#onemore-list').innerHTML=a.map(function(n){return'<div class="omrow">'+K.icon(n)+'<p><b>'+n+'</b> 하나로 '+c[n].length+'가지가 더 돼요<small>'+c[n].slice(0,3).join(', ')+(c[n].length>3?' 등':'')+'</small></p><button type="button" class="btn sm" data-shop="'+n+'">장보기에 담기</button></div>'}).join('')}
function float(){var b=$('#float'),n=Object.keys(box).length,r=$('#find').getBoundingClientRect();b.hidden=!n||r.top<innerHeight*.75;b.textContent=ready.length?'만들 수 있는 요리 '+ready.length+'개 보기':'비슷한 요리 보기'}
function draw(){$$('.chip').forEach(function(c){c.setAttribute('aria-pressed',!!box[c.dataset.ing])});mine();results();onemore();float()}
$('#ingredient-groups').addEventListener('click',function(e){var c=e.target.closest('.chip');if(c)set(c.dataset.ing,!box[c.dataset.ing])});
var mt=$('#more-toggle'),mi=$('#more-ings');function more(on){mi.hidden=!on;mt.setAttribute('aria-expanded',on);mt.textContent=on?'접기':'재료 '+INGS.length+'가지 모두 보기'}mt.onclick=function(){more(mi.hidden)};
var q=$('#ingredient-search'),na=$('#no-result-add');
q.oninput=function(){var v=q.value.trim(),f=v?K.find(v):null;$('.first').hidden=!!v;if(v)more(true);else more(false);mt.hidden=!!v;$$('.ing-cat-group').forEach(function(g){var n=0;$$('.chip',g).forEach(function(c){c.hidden=!!f&&f.indexOf(c.dataset.ing)<0;if(!c.hidden)n++});g.hidden=!n});na.hidden=!v||f.length>0;$('#no-result-add-btn').textContent='"'+v.slice(0,15)+'" 메모로 넣기'};
q.onkeydown=function(e){if(e.key!=='Enter')return;var f=K.find(q.value.trim());if(q.value.trim()&&f.length){var n=K.norm(q.value);set(K.IX[n]?n:f[0],true);q.value='';q.oninput();toast('냉장고에 넣었어요')}};
$('#no-result-add-btn').onclick=function(){var v=q.value.trim().slice(0,15);if(v)set(v,true);q.value='';q.oninput()};
$('#mine-list').addEventListener('click',function(e){var l=e.target.closest('li');if(!l)return;var n=l.dataset.n;if(e.target.closest('.x'))set(n,false);else if(e.target.closest('.fst')){box[n].f=box[n].f?0:1;save();draw()}});
$('#mine-list').addEventListener('change',function(e){var n=e.target.closest('li').dataset.n;box[n].d=e.target.value||undefined;save();draw()});
$('#clear-btn').onclick=function(){var old=box;box={};save();draw();toast('냉장고를 비웠어요. <button type="button" class="linkbtn" style="color:inherit" id="undo">되돌리기</button>',6000);$('#undo').onclick=function(){box=old;save();draw();$('.toast').hidden=true}};
$('#set-basic').onclick=function(){['계란','밥','김치','간장'].forEach(function(n){box[n]=box[n]||{}});save();draw();toast('계란, 밥, 김치, 간장을 넣었어요')};
var p=$('#pantry');p.checked=K.pantry();p.onchange=function(){S.set('pantry',p.checked);draw()};
$('#more-res').onclick=function(){lim+=24;results()};
$('#onemore-list').onclick=function(e){var b=e.target.closest('[data-shop]');if(b)toast(addShop([{n:b.dataset.shop}])?'장보기 목록에 담았어요':'이미 담겨 있어요')};
$('#float').onclick=function(){$('#find').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};
addEventListener('scroll',float,{passive:true});addEventListener('resize',float);
var last;$('#pick-any').onclick=function(){var pool=ready.length?ready:RECIPES.filter(function(r){return r.m<=15}).map(function(r){return K.match(r,K.has())}),x;do{x=pool[Math.floor(Math.random()*pool.length)]}while(pool.length>1&&x===last);last=x;var g=$('#any');if(!g){g=document.createElement('dialog');g.id='any';g.setAttribute('aria-label','아무거나 추천');document.body.appendChild(g)}
g.innerHTML='<h2 style="margin-top:0">오늘은 이거 어때요?</h2>'+K.card(x,ready.length>0)+'<div class="acts"><button type="button" class="btn" id="ag">다른 거</button><button type="button" class="btn" id="ax">닫기</button></div>';if(!g.open)g.showModal();$('#ag').onclick=$('#pick-any').onclick;$('#ax').onclick=function(){g.close()}};
if(!S.get('guided',0)){$('#guide').hidden=false}$('#guide-x').onclick=function(){S.set('guided',1);$('#guide').hidden=true};
try{if(!sessionStorage.getItem('door')){sessionStorage.setItem('door','1');var f=$('#fridge');f.classList.add('opening');setTimeout(function(){f.classList.remove('opening')},1100)}}catch(e){}
addEventListener('pageshow',function(e){if(e.persisted){box=K.fridge();draw()}});
draw();
})();
