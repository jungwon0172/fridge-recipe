(function(){
'use strict';
var d=document,H=d.documentElement,CK='cookie_consent';
var S=window.S={get:function(k,v){try{var x=JSON.parse(localStorage.getItem('fridge.'+k));return x==null?v:x}catch(e){return v}},set:function(k,v){try{localStorage.setItem('fridge.'+k,JSON.stringify(v))}catch(e){toast('저장 공간을 쓸 수 없어요. 비공개 창인지 확인해 주세요.')}},raw:function(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}};
window.$=function(q,r){return(r||d).querySelector(q)};window.$$=function(q,r){return[].slice.call((r||d).querySelectorAll(q))};
window.esc=function(s){return String(s).replace(/[&<>"']/g,function(c){return'&#'+c.charCodeAt(0)+';'})};
window.today=function(t){var x=t?new Date(t):new Date();return x.getFullYear()+'-'+('0'+(x.getMonth()+1)).slice(-2)+'-'+('0'+x.getDate()).slice(-2)};
var tt;window.toast=function(h,ms){var t=$('.toast');if(!t){t=d.createElement('div');t.className='toast';t.setAttribute('role','status')}(d.querySelector('dialog[open]')||d.body).appendChild(t);t.innerHTML=h;t.hidden=false;clearTimeout(tt);tt=setTimeout(function(){t.hidden=true},ms||3000)};
window.badge=function(){var n=S.get('shop',[]).filter(function(x){return!x.g}).length,a=$('.tabbar a[href="/shopping.html"]'),i=a&&$('i',a);if(!a)return;if(!i){i=d.createElement('i');a.appendChild(i)}i.textContent=n;i.hidden=!n};
window.addShop=function(list){var s=S.get('shop',[]),n=0;list.forEach(function(x){if(!s.some(function(y){return y.n===x.n&&!y.g})){s.push(x);n++}});S.set('shop',s);badge();return n};
window.shareText=function(title,text,url){if(navigator.share){navigator.share({title:title,text:text,url:url}).catch(function(e){if(e.name!=='AbortError')copy()})}else copy();
function copy(){var v=text+(url?'\n'+url:'');(navigator.clipboard?navigator.clipboard.writeText(v):Promise.reject()).then(function(){toast('복사했어요. 카카오톡에 붙여넣으세요.')},function(){var a=d.createElement('textarea');a.value=v;d.body.appendChild(a);a.select();try{d.execCommand('copy');toast('복사했어요. 카카오톡에 붙여넣으세요.')}catch(e){}a.remove()})}};
/* 화면 */
var b=$('#btn-big'),t=$('#btn-theme');b.setAttribute('aria-pressed',H.dataset.big==='1');
b.onclick=function(){var on=H.dataset.big!=='1';if(on)H.dataset.big='1';else delete H.dataset.big;S.raw('fridge.big',on?'1':'0');b.setAttribute('aria-pressed',on)};
function tc(){$('meta[name=theme-color]').content=H.dataset.theme==='dark'?'#1B211D':'#F1F3ED'}tc();
t.onclick=function(){var on=H.dataset.theme!=='dark';if(on)H.dataset.theme='dark';else delete H.dataset.theme;S.raw('fridge.theme',on?'dark':'light');tc()};
/* 광고: 글 페이지에서만, 거부하면 부르지 않음 */
function ads(){var c=S.raw(CK);if(!d.body.dataset.ad||c==='declined'||window.__ads)return;window.__ads=1;window.adsbygoogle=window.adsbygoogle||[];if(c!=='accepted')window.adsbygoogle.requestNonPersonalizedAds=1;var s=d.createElement('script');s.async=true;s.crossOrigin='anonymous';s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2557338953436433';d.head.appendChild(s)}
var k=$('#cookie-banner');function show(v){k.classList.toggle('show',v);d.body.classList.toggle('ck',v)}
if(!S.raw(CK))show(true);
$('.accept',k).onclick=function(){S.raw(CK,'accepted');show(false);if(window.adsbygoogle)window.adsbygoogle.requestNonPersonalizedAds=0;ads()};
$('.decline',k).onclick=function(){S.raw(CK,'declined');show(false);if(window.__ads)location.reload()};
var r=$('#consent-reset');if(r)r.onclick=function(){try{localStorage.removeItem(CK)}catch(e){}show(true)};
if(d.readyState==='complete')ads();else addEventListener('load',ads);
badge();
if('serviceWorker'in navigator&&location.protocol==='https:')addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})});
})();
