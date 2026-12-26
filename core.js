/* 재료 매칭과 카드: 첫 화면, 레시피 목록, 내 화면이 함께 씀 */
(function(){
'use strict';
var IX={},AL={};INGS.forEach(function(x,i){IX[x[0]]={i:i,g:x[1],d:x[2]};AL[x[0]]=x[0];x[3].forEach(function(a){AL[a]=x[0]})});
var K=window.K={IX:IX,BY:{},
norm:function(s){s=String(s).replace(/\s/g,'');return AL[s]||s},
find:function(q){q=q.replace(/\s/g,'');return INGS.filter(function(x){return x[0].indexOf(q)>-1||x[3].some(function(a){return a.indexOf(q)>-1})}).map(function(x){return x[0]})},
fridge:function(){return S.get('box',{})},
pantry:function(){return S.get('pantry',true)},
has:function(){var h={},f=K.fridge();Object.keys(f).forEach(function(n){h[n]=1});if(K.pantry())PANTRY.forEach(function(n){h[n]=1});return h},
left:function(n,o){if(!IX[n])return null;if(!o||!o.d||!IX[n].d)return null;return IX[n].d-Math.floor((Date.parse(today())-Date.parse(o.d))/864e5)},
match:function(r,h){var no=r.r.filter(function(n){return!h[n]}),so=no.filter(function(n){return r.x.indexOf(n)>-1}).slice(0,1),m=no.filter(function(n){return so.indexOf(n)<0}),use=r.r.concat(r.o).filter(function(n){return h[n]&&(PANTRY.indexOf(n)<0||K.fridge()[n])});return{r:r,miss:m,soft:so,use:use,rate:(r.r.length-m.length)/r.r.length}},
icon:function(n){return IX[n]?'<svg class="ic" aria-hidden="true"><use href="/icons.svg#i'+IX[n].i+'"/></svg>':'<span class="ic"></span>'},
flt:function(r,f){return f.every(function(x){return x==='q'?r.m<=10:r.g.indexOf(x)>-1})},
card:function(x,show){var r=x.r,h='';if(show){var full=!x.miss.length;h='<div class="gauge'+(full?' full':'')+'" role="img" aria-label="필수 재료 '+r.r.length+'개 중 '+(r.r.length-x.miss.length)+'개 있음"><i style="width:'+Math.round(x.rate*100)+'%"></i></div><p class="have'+(full?' full':'')+'">'+(full?x.soft.length?'바로 가능 ('+esc(x.soft[0])+' 없이)':'바로 만들 수 있어요':x.miss.length+'개 부족: '+esc(x.miss.slice(0,3).join(', '))+(x.miss.length>3?' 외':''))+'</p>'}
return'<a class="rcard" href="/recipe/'+r.s+'.html"><img src="/dish/'+r.s+'.svg" alt="" width="400" height="300" loading="lazy"><div class="rc"><span class="cat">'+(CATN[r.c[0]]||r.c[0])+'</span><h3>'+r.t+'</h3><p class="meta">'+r.m+'분 · '+r.d+'</p>'+h+'</div></a>'},
/* 탭과 조건 버튼 */
bar:function(cb){var st={c:'all',f:[]};$('#tabs').onclick=function(e){var b=e.target.closest('button');if(!b)return;st.c=b.dataset.cat;$$('button',this).forEach(function(x){x.setAttribute('aria-pressed',x===b)});cb(st)};$('#filters').onclick=function(e){var b=e.target.closest('button');if(!b)return;var on=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',on);st.f=$$('button[aria-pressed=true]',this).map(function(x){return x.dataset.f});cb(st)};return st}};
RECIPES.forEach(function(r){K.BY[r.s]=r});
})();
