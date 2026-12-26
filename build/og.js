// 공유 이미지(og/*.jpg)와 검색용 요리 그림(dish/*.jpg) 만들기: node build/og.js
let pw;try{pw=require('playwright')}catch(e){pw=require('/opt/node-tools/node_modules/playwright')}
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..'),all=JSON.parse(fs.readFileSync(path.join(__dirname,'og.json')));
const font=fs.readFileSync(path.join(__dirname,'fonts/BlackHanSans-Regular.ttf')).toString('base64');
const svg=s=>fs.readFileSync(path.join(R,'dish',s+'.svg'),'utf8');
(async()=>{const b=await pw.chromium.launch();
const css=`<style>@font-face{font-family:B;src:url(data:font/ttf;base64,${font})}*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;background:#F1F3ED;font-family:B;color:#26302A;overflow:hidden}#t{position:absolute;left:64px;top:64px;width:530px;height:502px;display:flex;flex-direction:column;justify-content:center}#c{color:#5E8367;font-size:34px}#h{font-size:82px;line-height:1.14;word-break:keep-all;margin:14px 0 20px}#m{font-size:32px;color:#5D6760}#s{position:absolute;left:0;bottom:-6px;font-size:30px;color:#3F5C46}#d{position:absolute;right:0;top:0;width:600px;height:630px}#d svg{width:100%;height:100%;display:block}</style>`;
async function work(list){const p=await b.newPage({viewport:{width:1200,height:630}}),q=await b.newPage({viewport:{width:1200,height:900}});
await p.setContent(css+'<div id=t><div id=c></div><div id=h></div><div id=m></div><div id=s>냉장고 파먹기</div></div><div id=d></div>');await p.evaluate(()=>document.fonts.load('80px B','가'));
await q.setContent('<style>*{margin:0}svg{width:1200px;height:900px;display:block}</style><div id=d></div>');
for(const x of list){await p.evaluate(([x,s])=>{c.textContent=x.cat;h.textContent=x.title;h.style.fontSize=(x.title.length>9?68:82)+'px';m.textContent=x.meta;d.innerHTML=s.replace('<svg','<svg preserveAspectRatio="xMidYMid slice"')},[x,svg(x.art||x.slug)]);await p.screenshot({path:path.join(R,'og',x.slug+'.jpg'),type:'jpeg',quality:82});
if(!x.art){await q.evaluate(s=>{d.innerHTML=s},svg(x.slug));await q.screenshot({path:path.join(R,'dish',x.slug+'.jpg'),type:'jpeg',quality:80})}}}
const cats=[['rice','밥','kimchi-fried-rice'],['noodles','면','tomato-pasta'],['soup','국·찌개','tofu-kimchi-jjigae'],['side-dish','반찬','egg-roll'],['anju','안주','corn-cheese'],['snack','간식','french-toast']].map(([s,n,a])=>({slug:'category-'+s,title:'자취 '+n+' 레시피',cat:'종류별 레시피',meta:'있는 재료로 만들기',art:all.some(x=>x.slug===a)?a:all.find(x=>x.cat===n).slug}));
const L=all.concat(cats,[{slug:'default',title:'오늘 냉장고에 뭐 있어?',cat:'자취 레시피 '+all.length+'가지',meta:'재료를 고르면 요리가 나와요',art:'bibimbap'},{slug:'ingredients',title:'재료별 자취 레시피',cat:'냉장고 재료 모음',meta:'고르는 법과 보관법까지',art:'japchae'}].map(x=>({...x,art:all.some(y=>y.slug===x.art)?x.art:all[0].slug})));
await Promise.all([0,1,2,3].map(i=>work(L.filter((_,j)=>j%4===i))));await b.close();console.log(L.length)})();
