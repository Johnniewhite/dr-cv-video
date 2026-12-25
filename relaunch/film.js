/* DR CV relaunch film. Every frame is a pure function of time: seek(t) in seconds.
   seek returns the lens and light values that post.c needs for that frame. */
const W=innerWidth,H=innerHeight,V=H>W,P=1800,BPM=120,BT=60/BPM,END=38;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t;
const bez=(x1,y1,x2,y2)=>x=>{if(x<=0)return 0;if(x>=1)return 1;let a=0,b=1,t=x;for(let i=0;i<24;i++){const X=3*x1*t*(1-t)**2+3*x2*t*t*(1-t)+t**3;if(X<x)a=t;else b=t;t=(a+b)/2}return 3*y1*t*(1-t)**2+3*y2*t*t*(1-t)+t**3};
const E={out:bez(.16,1,.3,1),io:bez(.7,0,.16,1),soft:bez(.45,0,.2,1),in:bez(.6,0,.9,.4),lin:x=>x};
const pr=(b,a,d,e=E.out)=>e(cl((b-a)/d));
const el=(p,h)=>{const d=document.createElement('div');d.innerHTML=h.trim();const n=d.firstChild;p.appendChild(n);return n};

if(V)document.documentElement.classList.add('v');
/* ---------- Mail: the replies people really get ---------- */
const w0=$('#w0');
const MAILS=[
 ['Your application','Thank you for your interest. <strong>Unfortunately,</strong> on this occasion we will not be taking your application any further.'],
 ['Re: Your application','<strong>We’ll keep your CV on file</strong> and be in touch if something suitable comes up.'],
 ['Update on your application','Due to the high volume of applications, <strong>we’re unable to give individual feedback.</strong>']];
const CUTS=[0,1.5,3,5];
const mails=MAILS.map(([s,b],i)=>el(w0,`<div class="mail" style="top:${i*3000}px;${i===2&&!V?'width:2700px':''}"><div class="from">Careers Team</div><div class="sub">${s}</div><div class="h"></div><div class="b">${b}</div></div>`));

/* ---------- Paper ---------- */
const w1=$('#w1');
const page=el(w1,`<div id="page" class="abs">
 <div class="abs" style="left:372px;top:330px;font-size:330px;font-weight:600;letter-spacing:-.05em;line-height:1">Alex Morgan</div>
 <div class="abs mut" style="left:384px;top:730px;font-size:104px">Product Operations, Lagos, Nigeria</div>
 <div class="abs rule" style="top:1010px"></div>
 <div class="abs lab" style="top:1140px">Profile</div>
 <div class="abs c" style="top:1118px;width:2360px"><span class="hl" id="h1">Hard-working team player seeking a challenging role in a dynamic company.</span></div>
 <div class="abs rule" style="top:1570px"></div>
 <div class="abs lab" style="top:1700px">Experience</div>
 <div class="abs c" style="top:1678px"><b>Operations Associate</b></div>
 <div class="abs c mut" style="top:1808px">Northline Studio, Lagos</div>
 <div class="abs c" style="top:1808px;text-align:right"><span class="hl" id="h2">2023 — Present</span></div>
 <div class="abs c" id="slot" style="top:1998px;height:400px"></div>
 <div class="abs c" style="top:2440px">Kept the supplier contact list up to date.</div>
 <div class="abs c" style="top:2690px"><b>Operations Assistant</b></div>
 <div class="abs c mut" style="top:2820px">Brightline Stores</div>
 <div class="abs c mut" style="top:2820px;text-align:right">2021 — 2023</div>
 <div class="abs c" style="top:3010px">Responsible for weekly stock reports.</div>
 <div class="abs c" style="top:3150px">Wrote guides for new starters and helped them set up their accounts.</div>
 <div class="abs rule" style="top:3560px"></div>
 <div class="abs lab" style="top:3690px">Education</div>
 <div class="abs c" style="top:3668px"><b>Bachelor of Science, Computer Science</b></div>
 <div class="abs c mut" style="top:3798px">2017 — 2021</div>
 <div class="abs rule" style="top:4120px"></div>
 <div class="abs lab" style="top:4250px">Skills</div>
 <div class="abs c" style="top:4228px">Customer onboarding, process documentation,<br>cross-functional collaboration</div>
 <div class="abs rule" style="top:4680px"></div>
 <div class="abs lab" style="top:4810px">Interests</div>
 <div class="abs c" style="top:4788px">Community football, mentoring, history podcasts</div>
 <div class="abs mut" style="left:384px;top:5900px;font-size:58px">Illustrative example</div>
</div>`);
/* The weak line, as words that can travel */
const BEF='Responsible for onboarding. Worked with support on the questions customers kept asking and we made the setup guide clearer.'.split(' ');
const AFT='Worked with the support team to turn recurring customer questions into a clearer setup guide.'.split(' ');
const PAIR=[[3,0],[4,1],[12-0,2],[5,3],[8,9],[9,8],[14,12-0],[16,13-0],[17,14-0]];
const slot=$('#slot'),PG=[...page.children].filter(e=>e!==slot);
const flow=(ws)=>{const p=el(slot,`<div style="position:absolute;left:0;top:0;width:${V?2420:2800}px;visibility:hidden">${ws.map(w=>`<span>${w}</span>`).join(' ')}</div>`);return p};
let words=[],BLINES=[],ZL=[],FL;
function buildWords(){
 const A=flow(BEF),Z=flow(AFT),pos=p=>$$('span',p).map(s=>({x:s.offsetLeft,y:s.offsetTop,w:s.offsetWidth,t:s.textContent}));
 const a=pos(A),z=pos(Z);A.remove();Z.remove();
 const key=s=>s.toLowerCase().replace(/[.,]/g,'').replace('customers','customer');
 const usedZ=new Set(),ord=[];
 a.forEach((w,i)=>{let j=z.findIndex((q,k)=>!usedZ.has(k)&&key(q.t)===key(w.t)&&!(key(w.t)==='the'&&i<10)&&!(V?/^(customer|clearer|the|guide)/:/^(customer|clearer)/).test(key(w.t)));if(j>=0)usedZ.add(j);ord.push(j)});
 const mk=(t)=>{const e=el(slot,`<div class="w">${t}</div>`);return e};
 a.forEach((w,i)=>{const j=ord[i];
  if(j<0)words.push({k:'cut',a:w,e:mk(w.t),i});
  else{words.push({k:'move',a:w,z:z[j],e:mk(w.t),i,j});if(z[j].t!==w.t)words.push({k:'moveIn',a:w,z:z[j],e:mk(z[j].t),i,j})}});
 z.forEach((w,j)=>{if(!usedZ.has(j))words.push({k:'add',z:w,e:mk(w.t),j})});
 const lines={};a.forEach(w=>{const l=lines[w.y]??={y:w.y,x:w.x,r:0};l.r=Math.max(l.r,w.x+w.w)});
 const zl={};z.forEach(w=>{const l=zl[w.y]??={y:w.y,x:w.x,r:0};l.r=Math.max(l.r,w.x+w.w)});
 const bars=(o,c)=>Object.values(o).map(l=>{const e=el(slot,`<div class="abs" style="left:${l.x-14}px;top:${l.y+12}px;width:${l.r-l.x+28}px;height:112px;background:${c};transform-origin:0 0;border-radius:6px"></div>`);slot.insertBefore(e,slot.firstChild);return e});
 BLINES=[bars(lines,'#d4ff3a'),bars(zl,'#1a2afb')];
 ZL=Object.values(zl);FL=el(slot,'<div class="abs" style="background:#1a2afb"></div>');slot.insertBefore(FL,slot.children[4]);
}
const note=(x,y,w,h,p)=>el(w1,`<div class="note" style="left:${x}px;top:${y}px;width:${w}px"><h3>${h}</h3>${p?`<p>${p}</p>`:''}</div>`);
const n1=note(...V?[240,1470,1960]:[1480,1480,1960],'This could be anyone.');
const n3=note(...V?[240,2470,2160]:[1300,2350,2000],'“Responsible for”<br>tells a reader nothing.');

/* ---------- Type cards ---------- */
const cards=[];
/* [in, out, size, lines, colour]; a word prefixed with ~ is dimmed */
const card=(a,b,size,lines,opt={})=>{let id=cards.length,n=0;
 const e=el($('#cards'),`<div class="card" style="font-size:${size*(V?.74:1)}px;${opt.css||''}">${lines.map(l=>`<div class="ln">${l.split(' ').map(w=>w==='@'?`<i>${LOGO('k'+id)}</i>`:`<i data-n="${n++}" style="${w[0]==='~'?'color:rgba(255,255,255,.5)':''}">${w.replace('~','')}&nbsp;</i>`).join('')}</div>`).join('')}</div>`);
 $$('.ln',e).forEach(l=>{const w=l.lastElementChild;w.innerHTML=w.innerHTML.replace(/&nbsp;$/,'')});
 cards.push({a,b,e,w:$$('i',e),st:opt.st??.32,...opt})};
card(5,8,V?172:158,V?['Nobody','tells you why.']:['Nobody tells you why.'],{st:.3});
card(8,10,V?190:210,['@ does.'],{st:.4});
card(24,27,V?168:168,['Same work.','Said properly.'],{st:.5});
card(27,32,V?148:136,V?['Your CV talks','about you when','you’re not in','the room.']:['Your CV talks about you','when you’re not in the room.'],{st:.2});
const fin=el($('#cards'),`<div class="card"><div id="fl" style="width:${V?760:860}px;color:#fff">${LOGO('fin')}</div><div id="fu" style="font-size:${V?116:116}px;font-weight:600;margin-top:${V?96:84}px;letter-spacing:-.03em">drcv.ai</div><div id="fs" style="font-size:${V?50:46}px;font-weight:450;margin-top:26px;color:rgba(255,255,255,.78);letter-spacing:-.015em">An honest second opinion on your CV. Free, no sign-up.</div></div>`);
$('#fl .logo').style.cssText='width:100%;height:auto;transform:none;margin:0';
if(V)$('#fs').style.cssText+=';max-width:820px;line-height:1.35';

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

const paper=path(V?[
 {at:10,mv:0,x:1440,y:1750,s:.56,rx:38,ry:-14,rz:9,A:46},
 {at:11.9,mv:1.9,x:1440,y:1620,s:.655,rx:16,ry:-10,rz:2.6,A:40,e:E.out},
 {at:14.6,mv:1.4,x:1450,y:2330,s:.65,rx:18,ry:10,rz:-2.6,A:40},
 {at:18.2,mv:1.7,x:1450,y:2200,s:.66,rx:12,ry:-7,rz:1.4,A:36},
 {at:24.1,mv:1.3,x:1450,y:2130,s:1.15,rx:0,ry:0,rz:0,A:10,e:E.in},
]:[
 {at:10,mv:0,x:2500,y:1750,s:.55,rx:42,ry:-20,rz:11,A:46},
 {at:11.9,mv:1.9,x:2520,y:1440,s:.76,rx:17,ry:-13,rz:3,A:42,e:E.out},
 {at:14.6,mv:1.4,x:2540,y:2260,s:.64,rx:19,ry:12,rz:-3,A:42},
 {at:18.2,mv:1.7,x:2650,y:2160,s:.615,rx:13,ry:-8,rz:1.6,A:38},
 {at:24.1,mv:1.3,x:2640,y:2130,s:1.25,rx:0,ry:0,rz:0,A:10,e:E.in},
]);
const mailCam=V?[path([{at:0,mv:0,x:1120,y:830,s:.70,rx:16,ry:-15,rz:3,A:46}]),path([{at:1.5,mv:0,x:1120,y:3720,s:.69,rx:18,ry:15,rz:-3,A:46}]),path([{at:3,mv:0,x:1130,y:6900,s:.68,rx:18,ry:-12,rz:2,A:44}])]
 :[path([{at:0,mv:0,x:2700,y:650,s:.84,rx:17,ry:-19,rz:4,A:48}]),path([{at:1.5,mv:0,x:1040,y:3610,s:.70,rx:20,ry:18,rz:-4,A:48}]),path([{at:3,mv:0,x:1330,y:6760,s:.70,rx:20,ry:-14,rz:3,A:46}])];

const show=(e,o)=>{e.style.opacity=o;e.style.visibility=o<=.001?'hidden':'visible'};
const lift=(e,u,z=150)=>{show(e,cl(u*1.6));e.style.transform=`translate3d(0,${(1-u)*120}px,${z*u}px) rotateX(${(1-u)*-14}deg)`};
const vis=(e,on)=>e.style.display=on?'block':'none';
let ready=false;

window.seek=t=>{
 if(!ready){buildWords();ready=true}
 const b=t/BT;let g=[0,0,0],lamp=[W/2,H/2,W,H,0,0],hal=.03,vg=.35,gr=2.1;
 const cardOn=(x,y)=>b>=x&&b<y;
 /* mail: three cuts on 0, 1.5 and 3; each shot lands already moving */
 const m=b<5?(b<1.5?0:b<3?1:2):-1;vis(w0,m>=0);
 if(m>=0){const c=mailCam[m](b),md=b-CUTS[m],u=pr(b,CUTS[m]-(m?0:.35),1.5,bez(.1,.8,.2,1));
  c.s*=.86+.14*u+.03*md;c.ry+=[-9,9,-8][m]*(1-u)+[2.4,-2.4,2][m]*md;c.rx+=8*(1-u);c.x+=[-1,1,-1][m]*260*(1-u);g=setCam(w0,c);mails.forEach((e,i)=>vis(e,i===m));w0.style.opacity=1;
  lamp=[W*.5,H*.5,W*(V?.95:.66),H*(V?.62:1),1,.10]}
 /* paper */
 const pOn=b>=10&&b<24.4;vis(w1,pOn);
 if(pOn){const c=paper(b),fl=pr(b,22.95,1.05,E.lin);
  const rev=pr(b,9.7,2.2,E.out);
  g=setCam(w1,c);
  const q=project(c,mix(-600,c.x,rev),mix(700,c.y,rev)),s1=V?[W*1.05,H*.66]:[W*.72,H*1.0];
  lamp=[q[0],q[1],mix(W*.3,s1[0],rev),mix(H*.5,s1[1],rev),1-cl(fl*1.4),.09];
  const h=(e,a,d,col)=>{e.style.backgroundImage=`linear-gradient(${col},${col})`;e.style.backgroundSize=`${100*pr(b,a,d,E.soft)}% 78%`};
  h($('#h1'),10.5,1,'#d4ff3a');
  lift(n1,pr(b,11,1)*(1-pr(b,13.2,.5,E.in)));
  lift(n3,pr(b,14.6,1)*(1-pr(b,16.8,.5,E.in)));
  /* the change: the rest of the page steps back */
  const bk=1-.74*pr(b,16.9,1.2,E.soft);PG.forEach(e=>e.style.opacity=bk);
  const MO=17,mv=i=>pr(b,MO+.3+i*.05,1.6,E.io),hlB=pr(b,13.9,.9,E.soft),bl=pr(b,20,1,E.soft);
  BLINES[0].forEach((l,i,a)=>{const n=a.length;l.style.transform=`scaleX(${cl(hlB*n-i)})`;l.style.opacity=1-pr(b,MO,.6,E.soft)});
  BLINES[1].forEach((l,i,a)=>l.style.transform=`scaleX(${cl(bl*a.length-i)})`);
  /* the highlight itself grows until it is the whole room */
  const x0=-14,x1=Math.max(...ZL.map(l=>l.r))+14,y0=ZL[0].y+12,y1=ZL.at(-1).y+124,gr1=(Math.exp(5*fl)-1)/(Math.exp(5)-1)*5200,f0=pr(b,22.75,.25,E.soft);
  show(FL,f0);FL.style.left=x0-gr1+'px';FL.style.top=y0-gr1+'px';FL.style.width=x1-x0+2*gr1+'px';FL.style.height=y1-y0+2*gr1+'px';
  const lit=z=>{const i=ZL.findIndex(l=>l.y===z.y),l=ZL[i];return(z.x+z.w/2-l.x)/(l.r-l.x)<cl(bl*ZL.length-i)},wo=1-pr(b,23.2,.55,E.soft);
  words.forEach(w=>{const s=w.e.style;if(w.z)s.color=lit(w.z)&&b>19.9?'#fff':'';
   if(w.k==='cut'){const u=pr(b,MO+.05+w.i*.025,.6,E.soft);s.left=w.a.x+'px';s.top=w.a.y+'px';s.opacity=1-u;s.filter=u>0&&u<1?`blur(${u*16}px)`:'none';s.transform=`translateY(${-50*u}px)`}
   else if(w.k==='add'){const u=pr(b,MO+1.6+w.j*.055,.8);s.left=w.z.x+'px';s.top=w.z.y+'px';s.opacity=u*wo;s.filter=u>0&&u<1?`blur(${(1-u)*14}px)`:'none';s.transform=`translateY(${(1-u)*46}px)`}
   else{const u=mv(w.j);s.left=mix(w.a.x,w.z.x,u)+'px';s.top=mix(w.a.y,w.z.y,u)-Math.sin(Math.PI*u)*(/^questions/.test(w.a.t)?0:24)+'px';
    const differs=w.a.t!==w.z.t;s.opacity=(w.k==='moveIn'?cl(u*3-1.5):differs?1-cl(u*3-1.5):1)*wo}});
 }
 /* background glow behind cards */
 $('#glow').style.background=b>=5&&b<10?'radial-gradient(60% 62% at 50% 112%,rgba(30,48,255,.42),rgba(8,12,60,0) 100%)':'none';
 show($('#cob'),pr(b,23.95,.35,E.soft));if(b>=23.95){vg=.22;hal=.05}
 /* type */
 cards.forEach(c=>{const on=b>=c.a&&b<c.b;c.e.style.display=on?'flex':'none';if(!on)return;
  const o=pr(b,c.b-.25,.25,E.in);c.e.style.transform=`scale(${1+.035*(b-c.a)/(c.b-c.a)+.03*o})`;c.e.style.opacity=1-o;c.e.style.filter=o>0?`blur(${o*10}px)`:'none';
  c.w.forEach((w,i)=>{const u=pr(b,c.a-.12+i*c.st,.9);w.style.opacity=u;w.style.transform=`translateY(${(1-u)*34}px)`;w.style.filter=u<1?`blur(${(1-u)*12}px)`:'none'})});
 fin.style.display=b>=32?'flex':'none';
 if(b>=32){[['#fl',31.85],['#fu',32.8],['#fs',33.4]].forEach(([s,a])=>{const u=pr(b,a,1.2),e=$(s);e.style.opacity=u;e.style.transform=`translateY(${(1-u)*36}px)`;e.style.filter=u<1?`blur(${(1-u)*10}px)`:'none'})}
 return[...g,...lamp,hal,vg,gr].map(x=>+x.toFixed(6)).join(' ')};
/* Beats where things travel fast enough to need a sampled shutter */
const FAST=[[0,.9],[1.5,2.4],[3,3.9],[10,12],[13.1,14.7],[16.9,20.9],[22.7,24.2]];
window.isFast=t=>FAST.some(([a,b])=>t/BT>=a&&t/BT<=b);window.DUR=END*BT;window.fontsOK=document.fonts.load('500 40px Onest').then(()=>document.fonts.load('600 40px Onest')).then(()=>document.fonts.ready).then(()=>1);
if(!navigator.webdriver&&location.hash!=='#r'){const s=performance.now();fontsOK.then(()=>{(function f(){seek(((performance.now()-s)/1000)%DUR);requestAnimationFrame(f)})()})}
