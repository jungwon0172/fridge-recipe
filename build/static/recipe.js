(function(){
'use strict';
var D=JSON.parse($('#rdata').textContent),PAN=['소금','식용유','간장','설탕'],box=S.get('box',{}),pantry=S.get('pantry',true),mul=1,spoon=false;
var has=function(n){return box[n]||(pantry&&PAN.indexOf(n)>-1)},any=Object.keys(box).length;
/* 양 계산 */
var NUM='(\\d+(?:\\.\\d+)?과 \\d+\\/\\d+|\\d+\\/\\d+|\\d+(?:\\.\\d+)?(?:~\\d+(?:\\.\\d+)?)?)';
var U=new RegExp(NUM+'(?=(?:큰술|작은술|g|ml|컵|공기|개|모|봉|장|줄|대|캔|쪽|마리|팩|줌|인분|송이|단|통)(?!씩|째|월))','g');
function val(s){var m=s.match(/^(\d+(?:\.\d+)?)과 (\d+)\/(\d+)/);if(m)return+m[1]+m[2]/m[3];m=s.match(/^(\d+)\/(\d+)/);return m?m[1]/m[2]:+s}
function fmt(x){if(x>=20)return String(Math.round(x));var w=Math.floor(x+1e-6),f=x-w,b=[[0,''],[.25,'1/4'],[1/3,'1/3'],[.5,'1/2'],[2/3,'2/3'],[.75,'3/4'],[1,'']].reduce(function(p,c){return Math.abs(c[0]-f)<Math.abs(p[0]-f)?c:p});if(b[0]===1)w++;if(!w&&!b[1])return'1/4';return b[1]?(w?w+'과 ':'')+b[1]:String(w)}
function sc(s,k){return s.replace(U,function(m){return m.split('~').map(function(p){return fmt(val(p)*k)}).join('~')})}
var LIQ=/간장|식초|기름|식용유|맛술|액젓|우유|레몬|물|소스/;
function sp(n,s){return s.replace(new RegExp(NUM+'(큰술|작은술|ml|컵)','g'),function(_,x,u){var v=x.indexOf('~')>-1?(+x.split('~')[0]+ +x.split('~')[1])/2:val(x);if(u==='큰술')return LIQ.test(n)&&n!=='굴소스'?'밥숟가락 가득 '+fmt(v*4/3):'밥숟가락 볼록 '+fmt(v);if(u==='작은술')return'티스푼 '+fmt(v);if(u==='컵')v*=200;return v<45?x+u:'종이컵 '+fmt(v/180)})}
var walk=[];$$('.steps p').forEach(function(p){var w=document.createTreeWalker(p,4),t;while(t=w.nextNode())if(!t.parentNode.closest('.tm'))walk.push([t,t.data])});
function amounts(){var L=D.core.concat(D.opt);$$('.ing-list li').forEach(function(li,i){var q=sc(L[i][1],mul);$('.q',li).textContent=spoon?sp(L[i][0],q):q});walk.forEach(function(w){w[0].data=sc(w[1],mul)});
$('#serv-note').textContent=mul===1?D.y+' 기준이에요.':$('.serv [aria-pressed=true]').textContent+' 양으로 바꿨어요. 양이 늘면 익는 시간이 조금 길어지고, 간은 조금 덜 넣고 맞추는 게 안전해요.'}
$('.serv').onclick=function(e){var b=e.target.closest('button');if(!b)return;$$('button',this).forEach(function(x){x.setAttribute('aria-pressed',x===b)});mul=+b.dataset.m;amounts()};
$('#spoon').onclick=function(){spoon=!spoon;this.setAttribute('aria-pressed',spoon);this.textContent=spoon?'큰술과 ml로 보기':'숟가락과 종이컵으로 보기';$('#spoons').hidden=!spoon;amounts()};
if(any)$$('#ings .ing-list:not(.opt) li').forEach(function(li){if(!has(li.dataset.n))li.classList.add('no')});
/* 타이머 */
var T=[],ac;function beep(){try{for(var i=0;i<6;i++){var o=ac.createOscillator(),g=ac.createGain();o.connect(g);g.connect(ac.destination);o.frequency.value=880;g.gain.value=.25;o.start(ac.currentTime+i*.4);o.stop(ac.currentTime+i*.4+.2)}}catch(e){}if(navigator.vibrate)navigator.vibrate([300,150,300,150,300])}
function mm(s){return Math.floor(s/60)+':'+('0'+s%60).slice(-2)}
function tick(){var w=$('#timers');T.forEach(function(t){var l=Math.max(0,Math.ceil((t.e-Date.now())/1000));t.el.firstChild.textContent=l?mm(l):t.n+' 끝!';if(!l&&!t.x){t.x=1;t.el.className='end';beep()}});if(w&&!T.length)w.remove()}
setInterval(tick,500);
function start(b){try{ac=ac||new(window.AudioContext||window.webkitAudioContext)();ac.resume()}catch(e){}var w=$('#timers');if(!w){w=document.createElement('div');w.id='timers'}($('#cook[open]')||document.body).appendChild(w);var t={e:Date.now()+b.dataset.s*1000,n:b.textContent};t.el=document.createElement('div');t.el.innerHTML='<span></span><button type="button" aria-label="타이머 끄기">×</button>';t.el.lastChild.onclick=function(){T.splice(T.indexOf(t),1);t.el.remove();tick()};w.appendChild(t.el);T.push(t);tick();toast(b.textContent+' 타이머를 시작했어요. 화면을 켜 두세요.')}
document.addEventListener('click',function(e){var b=e.target.closest('.tm');if(b)return start(b);b=e.target.closest('.term');if(b){var x=D.terms[b.dataset.t];toast('<b>'+x[0]+'</b>'+x[1],7000)}});
/* 요리 모드 */
var i=0,wl,g;function lock(){if(navigator.wakeLock&&g&&g.open)navigator.wakeLock.request('screen').then(function(l){wl=l;$('#wk').textContent='화면이 꺼지지 않아요'},function(){$('#wk').textContent=''})}
function step(){var P=$$('.steps p');$('.cs',g).innerHTML='<p class="ct">'+(i?'':'재료를 먼저 꺼내 두세요: '+D.core.map(function(c){return esc(c[0])}).join(', '))+'</p><p>'+P[i].innerHTML+'</p>';$('#cn').textContent=D.title+' '+(i+1)+' / '+P.length;$('.prog i',g).style.width=(i+1)/P.length*100+'%';$('#cp').disabled=!i;$('#cx').textContent=i===P.length-1?'다 됐어요':'다음'}
$('#cook-go').onclick=function(){if(!g){g=document.createElement('dialog');g.id='cook';g.setAttribute('aria-label','요리 모드');g.innerHTML='<header><span id="cn"></span><button type="button" class="x" id="cc" aria-label="요리 모드 닫기">×</button></header><div class="prog"><i></i></div><div class="cs" aria-live="polite"></div><p class="note" id="wk"></p><footer><button type="button" class="btn" id="cp">이전</button><button type="button" class="btn pri" id="cx">다음</button></footer>';document.body.appendChild(g);$('#cc').onclick=function(){g.close()};$('#cp').onclick=function(){if(i){i--;step()}};$('#cx').onclick=function(){if(i<D.steps.length-1){i++;step()}else{g.close();$('#log').scrollIntoView()}};g.onclose=function(){if(wl)wl.release();wl=null;var w=$('#timers');if(w)document.body.appendChild(w)};g.onkeydown=function(e){if(e.key==='ArrowRight')$('#cx').click();if(e.key==='ArrowLeft')$('#cp').click()}}i=0;g.showModal();step();lock();var w=$('#timers');if(w)g.appendChild(w)};
document.addEventListener('visibilitychange',function(){if(!document.hidden)lock()});
/* 저장·장보기·공유 */
var fb=$('#fav');function fv(){var on=S.get('fav',[]).indexOf(D.slug)>-1;fb.setAttribute('aria-pressed',on);fb.textContent=on?'저장됨':'저장'}fv();
fb.onclick=function(){var f=S.get('fav',[]),k=f.indexOf(D.slug);if(k>-1)f.splice(k,1);else f.unshift(D.slug);S.set('fav',f);fv();toast(k>-1?'저장을 풀었어요':'저장했어요. <a href="/saved.html">저장한 레시피 보기</a>')};
$('#to-shop').onclick=function(){var a=D.core.filter(function(c){return!has(c[0])});if(!a.length)return toast('필수 재료가 모두 있어요');var n=addShop(a.map(function(c){return{n:c[0],q:sc(c[1],mul),r:D.title}}));toast(n?n+'가지를 담았어요. <a href="/shopping.html">장보기 목록 보기</a>':'이미 모두 담겨 있어요')};
$('#share').onclick=function(){shareText(D.title,D.title+' 만드는 법\n재료: '+D.core.map(function(c){return c[0]+' '+c[1]}).join(', '),location.href.split('#')[0].split('?')[0])};
/* 만든 기록 */
var star=0,L=S.get('log',[]),prev=L.filter(function(x){return x.s===D.slug})[0];if(prev&&prev.m)$('#memo').placeholder='지난 메모: '+prev.m;
$('.stars').onclick=function(e){var b=e.target.closest('button');if(!b)return;star=+b.dataset.v;$$('button',this).forEach(function(x){x.classList.toggle('on',+x.dataset.v<=star);x.setAttribute('aria-pressed',+x.dataset.v===star)})};
$('#used').insertAdjacentHTML('beforeend',D.core.filter(function(c){return PAN.indexOf(c[0])<0}).map(function(c){return'<label><input type="checkbox" value="'+esc(c[0])+'">'+esc(c[0])+'</label>'}).join(''));
$('#made').onclick=function(){var u=$$('#used input:checked').map(function(x){return x.value});box=S.get('box',{});u.forEach(function(n){delete box[n]});S.set('box',box);L=S.get('log',[]);L.unshift({s:D.slug,t:D.title,d:today(),v:star,m:$('#memo').value.trim(),u:u});S.set('log',L);this.disabled=true;this.textContent='기록했어요';toast((u.length?u.length+'가지를 냉장고에서 비웠어요. ':'기록했어요. ')+'<a href="/saved.html">기록 보기</a>',5000)};
})();
