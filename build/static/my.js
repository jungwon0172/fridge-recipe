(function(){
'use strict';
/* 장보기 */
if($('#slist')){
var draw=function(){var s=S.get('shop',[]);$('#slist').innerHTML=s.map(function(x,i){return'<li class="'+(x.g?'got':'')+'"><label><input type="checkbox" data-i="'+i+'"'+(x.g?' checked':'')+'>'+K.icon(x.n)+'<span>'+esc(x.n)+(x.q?' '+esc(x.q):'')+(x.r?' <small>'+esc(x.r)+'</small>':'')+'</span></label><button type="button" class="x" data-x="'+i+'" aria-label="'+esc(x.n)+' 지우기">×</button></li>'}).join('');$('#sempty').hidden=!!s.length;$('#sacts').hidden=$('#snote').hidden=!s.length;badge()};
$('#sadd').onsubmit=function(e){e.preventDefault();var v=$('#sname').value.trim();if(!v)return;addShop([{n:K.norm(v)}]);$('#sname').value='';draw()};
$('#slist').onchange=function(e){var s=S.get('shop',[]);s[e.target.dataset.i].g=e.target.checked;S.set('shop',s);draw()};
$('#slist').onclick=function(e){var b=e.target.closest('.x');if(!b)return;var s=S.get('shop',[]);s.splice(b.dataset.x,1);S.set('shop',s);draw()};
$('#sclear').onclick=function(){var o=S.get('shop',[]);S.set('shop',[]);draw();toast('모두 지웠어요. <button type="button" class="linkbtn" style="color:inherit" id="undo">되돌리기</button>',6000);$('#undo').onclick=function(){S.set('shop',o);draw();$('.toast').hidden=true}};
$('#sdone').onclick=function(){var s=S.get('shop',[]),b=K.fridge(),n=0;s.forEach(function(x){if(x.g){b[x.n]={d:today()};n++}});if(!n)return toast('산 것에 먼저 표시해 주세요');S.set('box',b);S.set('shop',s.filter(function(x){return!x.g}));draw();toast(n+'가지를 오늘 산 재료로 넣었어요. <a href="/">내 냉장고 보기</a>',5000)};
$('#sshare').onclick=function(){var a=S.get('shop',[]).filter(function(x){return!x.g});if(!a.length)return toast('살 것이 남아 있지 않아요');shareText('장보기 목록','장보기 목록\n'+a.map(function(x){return'- '+x.n+(x.q?' '+x.q:'')}).join('\n'))};
draw()}
/* 저장·기록 */
if($('#favs')){
var show=function(){var f=S.get('fav',[]).filter(function(s){return K.BY[s]}),L=S.get('log',[]),m=today().slice(0,7),M=L.filter(function(x){return x.d.slice(0,7)===m}),u=[];M.forEach(function(x){u=u.concat(x.u||[])});
$('#stat').innerHTML='<h2>이번 달에 비운 재료</h2><p><b>'+u.length+'</b>개 · 요리 '+M.length+'번</p><p class="note">'+(u.length?esc(u.filter(function(x,i){return u.indexOf(x)===i}).join(', ')):'요리한 뒤 "만들었어요"를 누르고 다 쓴 재료에 표시하면 여기에 쌓여요.')+'</p>';
$('#favs').innerHTML=f.length?'<div class="card-grid">'+f.map(function(s){return K.card(K.match(K.BY[s],K.has()),Object.keys(K.fridge()).length)}).join('')+'</div>':'<p class="note">레시피에서 "저장"을 누르면 여기에 모여요. <a href="/recipes.html">레시피 둘러보기</a></p>';
$('#logs').innerHTML=L.length?L.map(function(x,i){return'<li><div><a href="/recipe/'+encodeURIComponent(x.s)+'.html"><b>'+esc(x.t)+'</b></a> <span class="s">'+'★'.repeat(Math.min(5,+x.v||0))+'</span><br><span class="note">'+esc(x.d)+(x.m?' · '+esc(x.m):'')+'</span></div><button type="button" class="x" data-i="'+i+'" aria-label="기록 지우기">×</button></li>'}).join(''):'<li class="note">아직 기록이 없어요.</li>'};
$('#logs').onclick=function(e){var b=e.target.closest('.x');if(b){var L=S.get('log',[]);L.splice(b.dataset.i,1);S.set('log',L);show()}};
var KEYS=['box','shop','fav','log','pantry'];
$('#bk').onclick=function(){var o={app:'fridge'};KEYS.forEach(function(k){o[k]=S.get(k,null)});var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(o)],{type:'application/json'}));a.download='냉장고파먹기-기록-'+today()+'.json';a.click()};
$('#rs').onchange=function(){var f=this.files[0],r=new FileReader();if(!f)return;r.onload=function(){try{var o=JSON.parse(r.result),A=Array.isArray;if(o.app!=='fridge')throw 0;if(o.box&&typeof o.box==='object'&&!A(o.box))S.set('box',o.box);['shop','fav','log'].forEach(function(k){if(A(o[k]))S.set(k,o[k].filter(function(x){return k==='fav'?typeof x==='string':x&&(k==='log'?typeof x.d==='string':typeof x.n==='string')}))});if(typeof o.pantry==='boolean')S.set('pantry',o.pantry);show();badge();toast('기록을 불러왔어요')}catch(e){toast('이 사이트에서 내려받은 파일이 아니에요')}};r.readAsText(f);this.value=''};
show()}
/* 3일 식단 */
if($('#plan')){
var n=1,plan=[];
var make=function(){var box=K.fridge(),h=K.has(),ns=Object.keys(box),used={},pick={};plan=[];
for(var i=0;i<3*n;i++){var best=null,bs=-1e9;RECIPES.forEach(function(r){if(pick[r.s]||['밥','면','국찌개','반찬'].indexOf(r.c[0])<0)return;var x=K.match(r,h),s=-3*x.miss.length+Math.random()*1.5;x.use.forEach(function(k){var l=K.left(k,box[k]);if(l==null)l=K.IX[k]&&K.IX[k].d||30;s+=(l<=3?3:l<=7?2:.7)/(1+2*(used[k]||0))});if(i&&plan[i-1].r.c[0]===r.c[0])s-=1;if(s>bs){bs=s;best=x}});pick[best.r.s]=1;best.use.forEach(function(k){used[k]=(used[k]||0)+1});plan.push(best)}
var D=['오늘','내일','모레'];$('#plan').innerHTML=(ns.length?'':'<p class="tip">내 냉장고가 비어 있어서 아무거나 골랐어요. <a href="/">재료를 먼저 고르면</a> 있는 재료 위주로 짜 드려요.</p>')+D.map(function(t,d){return'<section class="day"><h2>'+t+'</h2><div class="meals">'+plan.slice(d*n,d*n+n).map(function(x){return'<a class="meal" href="/recipe/'+x.r.s+'.html"><img src="/dish/'+x.r.s+'.svg" alt=""><div><b>'+x.r.t+'</b><span>'+x.r.m+'분'+(x.r.c[0]==='반찬'?' · 밥과 함께':'')+(x.soft.length?' · '+x.soft[0]+' 없이':'')+'</span>'+(x.use.length?'<span>쓰는 재료: '+x.use.map(esc).join(', ')+'</span>':'')+'<span>'+(x.miss.length?'살 것: '+x.miss.join(', '):'살 것 없음')+'</span></div></a>'}).join('')+'</div></section>'}).join('')};
$('.serv').onclick=function(e){var b=e.target.closest('button');if(!b)return;$$('button',this).forEach(function(x){x.setAttribute('aria-pressed',x===b)});n=+b.dataset.n;make()};
$('#replan').onclick=make;$('#planshop').onclick=function(){var a=[];plan.forEach(function(x){x.miss.forEach(function(k){a.push({n:k,q:x.r.q[x.r.r.indexOf(k)],r:x.r.t})})});var c=addShop(a);toast(c?c+'가지를 담았어요. <a href="/shopping.html">장보기 목록 보기</a>':'새로 담을 재료가 없어요')};make()}
})();
