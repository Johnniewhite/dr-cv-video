/* Shared engine for the DR CV films: easing, type cards, camera and lens.
   Every frame is a pure function of time: a film defines seek(t) in seconds, which returns
   the lens and light values that post.c needs for that frame. */
const W=innerWidth,H=innerHeight,V=H>W,P=1800,BPM=120,BT=60/BPM,END=38;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t;
const bez=(x1,y1,x2,y2)=>x=>{if(x<=0)return 0;if(x>=1)return 1;let a=0,b=1,t=x;for(let i=0;i<24;i++){const X=3*x1*t*(1-t)**2+3*x2*t*t*(1-t)+t**3;if(X<x)a=t;else b=t;t=(a+b)/2}return 3*y1*t*(1-t)**2+3*y2*t*t*(1-t)+t**3};
const E={out:bez(.16,1,.3,1),io:bez(.7,0,.16,1),soft:bez(.45,0,.2,1),in:bez(.6,0,.9,.4),lin:x=>x};
const pr=(b,a,d,e=E.out)=>e(cl((b-a)/d));
const el=(p,h)=>{const d=document.createElement('div');d.innerHTML=h.trim();const n=d.firstChild;p.appendChild(n);return n};

if(V)document.documentElement.classList.add('v');
/* ---------- Type cards ---------- */
const cards=[];
/* [in, out, size, lines, colour]; ~word is dimmed, *word is lime, @ is the DR CV logo, # is Scout's */
const card=(a,b,size,lines,opt={})=>{let id=cards.length,n=0;
 const e=el($('#cards'),`<div class="card" style="font-size:${size*(V?.74:1)}px;${opt.css||''}">${lines.map(l=>`<div class="ln">${l.split(' ').map(w=>w==='@'?`<i>${LOGO('k'+id)}</i>`:w==='#'?`<i>${SCOUT('k'+id)}</i>`:`<i data-n="${n++}" style="${w[0]==='~'?'color:rgba(255,255,255,.5)':w[0]==='*'?'color:#d4ff3a':''}">${w.replace(/^[~*]/,'')}&nbsp;</i>`).join('')}</div>`).join('')}</div>`);
 $$('.ln',e).forEach(l=>{const w=l.lastElementChild;w.innerHTML=w.innerHTML.replace(/&nbsp;$/,'')});
 cards.push({a,b,e,w:$$('i',e),st:opt.st??.32,...opt})};
/* ---------- Camera ----------
   Each path is a list of holds. Between holds the camera eases; a slow drift never stops. */
const K=V?.62:1;
const path=(keys)=>b=>{let i=0;while(i<keys.length-1&&b>=keys[i+1].at-keys[i+1].mv)i++;
 const k=keys[i],n=keys[i],p=i?keys[i-1]:k;const u=i?(k.e||E.io)(cl((b-(k.at-k.mv))/k.mv)):1;const o={};
 for(const q of['x','y','s','rx','ry','rz','f','A'])o[q]=q==='s'?Math.exp(mix(Math.log(p[q]),Math.log(k[q]),u)):mix(p[q]??0,k[q]??0,u);
 const d=b-(keys[0].at);const D=k.dr??1,Dp=p.dr??1,dd=mix(Dp,D,u);
 o.ry+=dd*1.9*Math.sin(d*.27+.4);o.rx+=dd*1.2*Math.sin(d*.21+1.7);o.s*=1+dd*.016*Math.sin(d*.33);o.x+=dd*(k.vx||0)*(b-k.at);return o};
const setCam=(w,c)=>{const s=c.s*K;w.style.transform=`translate3d(${W/2}px,${H/2}px,${P-P/s}px) rotateX(${c.rx}deg) rotateY(${c.ry}deg) rotateZ(${c.rz||0}deg) translate3d(${-c.x}px,${-c.y}px,0)`;
 const r=Math.PI/180,nx=Math.sin(c.ry*r),ny=-Math.sin(c.rx*r)*Math.cos(c.ry*r),nz=Math.cos(c.rx*r)*Math.cos(c.ry*r),f=c.f||0,A=c.A||0;
 return[-A*f,A*(1+f)*nx/(P*nz),A*(1+f)*ny/(P*nz)]};
const project=(c,x,y)=>{const r=Math.PI/180,s=c.s*K;let X=x-c.x,Y=y-c.y,Z=0,a=(c.rz||0)*r;[X,Y]=[X*Math.cos(a)-Y*Math.sin(a),X*Math.sin(a)+Y*Math.cos(a)];a=c.ry*r;[X,Z]=[X*Math.cos(a)+Z*Math.sin(a),-X*Math.sin(a)+Z*Math.cos(a)];a=c.rx*r;[Y,Z]=[Y*Math.cos(a)-Z*Math.sin(a),Y*Math.sin(a)+Z*Math.cos(a)];Z+=P-P/s;const k=P/(P-Z);return[W/2+X*k,H/2+Y*k]};

const show=(e,o)=>{e.style.opacity=o;e.style.visibility=o<=.001?'hidden':'visible'};
const lift=(e,u,z=150)=>{show(e,cl(u*1.6));e.style.transform=`translate3d(0,${(1-u)*120}px,${z*u}px) rotateX(${(1-u)*-14}deg)`};
const vis=(e,on)=>e.style.display=on?'block':'none';
const drawCards=b=>{
 cards.forEach(c=>{const on=b>=c.a&&b<c.b;c.e.style.display=on?'flex':'none';if(!on)return;
  const o=pr(b,c.b-.25,.25,E.in);c.e.style.transform=`scale(${1+.035*(b-c.a)/(c.b-c.a)+.03*o})`;c.e.style.opacity=1-o;c.e.style.filter=o>0?`blur(${o*10}px)`:'none';
  c.w.forEach((w,i)=>{const u=pr(b,c.a-.12+i*c.st,.9);w.style.opacity=u;w.style.transform=`translateY(${(1-u)*34}px)`;w.style.filter=u<1?`blur(${(1-u)*12}px)`:'none'})});
};
window.DUR=END*BT;window.fontsOK=document.fonts.load('500 40px Onest').then(()=>document.fonts.load('600 40px Onest')).then(()=>document.fonts.ready).then(()=>1);
if(!navigator.webdriver&&location.hash!=='#r'){const s=performance.now();Promise.all([fontsOK,new Promise(r=>addEventListener('load',r))]).then(()=>{(function f(){seek(((performance.now()-s)/1000)%DUR);requestAnimationFrame(f)})()})}
/* Beats where things travel fast enough to need a sampled shutter */
let FAST=[];window.isFast=t=>FAST.some(([a,b])=>t/BT>=a&&t/BT<=b);
