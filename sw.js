var C='fridge-20261226a',CORE=['/','/recipes.html','/shopping.html','/saved.html','/plan.html','/style.css?v=20261226a','/common.js?v=20261226a','/core.js?v=20261226a','/home.js?v=20261226a','/list.js?v=20261226a','/recipe.js?v=20261226a','/my.js?v=20261226a','/data.js?v=20261226a','/icons.svg'];
self.addEventListener('install',function(e){e.waitUntil(caches.open(C).then(function(c){return c.addAll(CORE)}).then(function(){return self.skipWaiting()}))});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(x){return x.indexOf('fridge-')===0&&x!==C}).map(function(x){return caches.delete(x)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener('fetch',function(e){var r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
function put(x){if(x.ok){var y=x.clone();caches.open(C).then(function(c){c.put(r,y)})}return x}
if(r.mode==='navigate')e.respondWith(fetch(r).then(put).catch(function(){return caches.match(r,{ignoreSearch:true}).then(function(m){return m||caches.match('/')})}));
else e.respondWith(caches.match(r).then(function(m){return m||fetch(r).then(put)}))});
