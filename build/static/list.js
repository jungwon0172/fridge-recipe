(function(){
'use strict';
var lim=24,q=$('#rq'),st=K.bar(function(){lim=24;draw()}),any=Object.keys(K.fridge()).length;
function draw(){var v=q.value.replace(/\s/g,''),n=v&&K.norm(v),h=K.has();
var a=RECIPES.filter(function(r){return(st.c==='all'||r.c.indexOf(st.c)>-1)&&K.flt(r,st.f)&&(!v||r.t.replace(/\s/g,'').indexOf(v)>-1||r.r.concat(r.o).some(function(x){return x===n||x.indexOf(v)>-1}))}).map(function(r){return K.match(r,h)});
if(any)a.sort(function(x,y){return x.miss.length-y.miss.length||x.r.m-y.r.m});
$('#res-title').textContent=a.length+'개를 찾았어요';
$('#results').innerHTML=a.length?'<div class="card-grid">'+a.slice(0,lim).map(function(x){return K.card(x,any)}).join('')+'</div>':'<div class="empty"><p>찾는 요리가 없어요. 재료 이름으로 검색해 보세요.</p></div>';
var m=$('#more-res');m.hidden=a.length<=lim;m.textContent='더 보기 ('+Math.min(lim,a.length)+' / '+a.length+')'}
q.oninput=function(){lim=24;draw()};$('#more-res').onclick=function(){lim+=24;draw()};draw();
})();
