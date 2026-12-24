// spec JSON -> engine style + plan. Usage: node tools/gen.js content/videos/<id>.json work/<id>
const fs=require('fs'),path=require('path');
const [,,specPath,work]=process.argv;const spec=JSON.parse(fs.readFileSync(specPath));
const P=JSON.parse(fs.readFileSync(path.join(__dirname,'..','products.json')))[spec.product];
const d=JSON.parse(fs.readFileSync(path.join(work,'durs.json')));
const c=spec.accent||P.accent;const land=spec.format==='16x9';
const T=(text,o={})=>({k:'txt',text,font:o.font||`400 ${o.size||150}px Anton`,color:o.color==='accent'?c:(o.color||'#fff'),css:'text-align:center;line-height:1.02;text-transform:uppercase;'+(o.color==='accent'?`text-shadow:0 0 80px ${c}99;`:'')+(o.css||''),x:o.x||0,y:o.y||0,rev:o.rev||[0,0.22,1.25],ls:o.ls||[0.02,0.05,2]});
const S=(text,o={})=>T(text,{font:`800 ${o.size||60}px Inter`,css:'text-transform:none',rev:o.rev||[0.35,0.4,1.0],...o,size:undefined});
const PH=(src,o={})=>({k:'phone',src:'assets/'+src+'.jpg',w:o.w||640,x:o.x||0,y:o.y||0,rev:o.rev||[0,0.25,1.06]});
const WIDE=(src,o={})=>({k:'img',src:'assets/'+src+'.jpg',w:o.w||(land?960:1250),x:o.x||0,y:o.y||0,rev:o.rev||[0,0.25,1.06],css:`border:12px solid #070709;border-radius:36px;box-shadow:0 0 0 2px ${c}66,0 30px 90px ${c}44;`});
const ICON=(o={})=>({k:'img',src:P.icon,w:o.w||300,x:o.x||0,y:o.y||0,rev:o.rev||[0,0.3,1.3],css:`border-radius:22%;box-shadow:0 0 0 3px ${c},0 30px 90px ${c}66;`});
const B={T,S,PH,WIDE,ICON};
const dots={k:'dots',n:45,colors:[c,'#fff',c],size:[3,9],spread:land?[3000,1800,1800]:[2600,2600,1800],rise:50,glow:1};
let t=0;const shots=[],vo=[];const n=spec.shots.length;
spec.shots.forEach((s,i)=>{const len=Math.max(d[i]+0.7,s.min||2.6);const t0=+t.toFixed(2),t1=+(t+len).toFixed(2);
 const objs=(s.objs||[]).map(([k,a,o])=>B[k](a,o||{}));
 const fx=s.fx||(i===0?'punch':['push','focus','drift','push'][i%4]);const D=land?150:700;let cam,ease='lin';
 if(fx==='focus'&&!s.focus)s.focus=[0,-250,-400];
 if(fx==='punch'){cam=[['C',t0,{d:D+650}],['C',+(t0+.32).toFixed(2),{d:D+20}],['C',t1,{d:D-70}]];ease='eOut';}
 else if(fx==='focus'){const [fx_,fy,fd]=s.focus,tm=+(t0+len*.38).toFixed(2);cam=[['C',t0,{d:D+20}],['C',tm,{d:D}],['C',+(tm+.38).toFixed(2),{d:fd,x:fx_,y:fy}],['C',t1,{d:fd-50,x:fx_,y:fy}]];ease='eOut';}
 else if(fx==='drift'){cam=[['C',t0,{d:D+10,x:-70}],['C',t1,{d:D-50,x:70}]];}
 else if(fx==='still'){cam=[['C',t0,{d:D}],['C',t1,{d:D}]];}
 else {cam=[['C',t0,{d:D+80}],['C',t1,{d:D-110}]];}
 if(i>0&&spec.cta!==false)objs.push(S(P.pill.toUpperCase().includes('SOON')?'⏳ Coming soon on Google Play':'▶ Free on Google Play',{size:40,y:land?470:830,css:`text-transform:none;background:${c};padding:16px 38px;border-radius:60px;box-shadow:0 10px 40px ${c}88;white-space:nowrap`,rev:[0.5,0.35,1.1]}));
 const sh={t0,t1,objs:objs.concat([dots]),cam,ease};if(s.tr)sh.tr=s.tr;else if(i>0)sh.tr=['hit','zoom','slide'][i%3];
 if(s.l1||s.l2)sh.cap=[[+(t0+.08).toFixed(2),+(t1-.12).toFixed(2),s.l1||'',(s.l2||'').replace(/\*(.+?)\*/g,'<span class="hl">$1</span>')]];
 shots.push(sh);vo.push(+(t0+.2).toFixed(2));t=t1;});
const t0=+t.toFixed(2),t1=+(t+Math.max(5.5,d[n]+1.4)).toFixed(2);
shots.push({t0,t1,objs:[{k:'end'},dots],cam:[['C',t0,{d:0}],['C',t1,{d:0}]]});vo.push(+(t0+.4).toFixed(2));
const style={name:spec.id,transition:'hit',tin:.16,tout:.05,letterbox:0,grain:.05,
 vars:{bg:spec.bg||'#16121B',l1font:'700 34px Inter',l1c:c,l1tt:'uppercase',l1ls:'.3em',l2font:land?'400 84px Anton':'400 104px Anton',l2c:'#fff',l2tt:'uppercase',hl:c,capsh:'0 6px 30px #000',fx:'SCRIM',body:'#111',bezel:'#070709',rim:c+'66',pglow:`0 0 90px ${c}44`,flash:'#fff',...(land?{capTop:'50px'}:{})},
 orbs:[[c,15,25,950,.4],['#7C3AED',85,75,850,.35],[c,70,10,500,.25]],
 end:{icon:P.icon,title:P.title,iconShadow:`0 0 0 3px ${c},0 30px 90px ${c}66`,titleFont:'400 100px Anton',titleColor:'#fff',subColor:c,pillBg:'#F43F5E',pillColor:'#fff',creditColor:'#E5E7EB',pill:P.pill,sub:P.sub},dur:t1,shots};
let js='window.STYLE = '+JSON.stringify(style)+';';
js=js.replace(/\[\s*"C",\s*([\d.]+),\s*(\{[^}]*\})\s*\]/g,(m,t,o)=>`C(${t},${JSON.parse(o).d},${o})`).replace('"fx":"SCRIM"','"fx":SCRIM');
fs.writeFileSync(path.join(work,'style.js'),js);fs.writeFileSync(path.join(work,'plan.json'),JSON.stringify({dur:t1,vo,cuts:shots.map(s=>s.t0),land}));
console.log(spec.id,t1);
