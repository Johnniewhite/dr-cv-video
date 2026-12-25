/* DR CV relaunch film. Every frame is a pure function of time: seek(t) in seconds.
   seek returns the lens and light values that post.c needs for that frame. */
const W=innerWidth,H=innerHeight,V=H>W,P=1800,BPM=110,BT=60/BPM,END=92;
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
 ['Your application','Thank you for your interest. <strong>Unfortunately, on this occasion</strong> we will not be taking your application any further.'],
 ['Re: Your application','<strong>We’ll keep your CV on file</strong> and be in touch if something suitable comes up.'],
 ['Update on your application','<strong>Due to the high volume of applications,</strong> we’re unable to give individual feedback.']];
const mails=MAILS.map(([s,b],i)=>el(w0,`<div class="mail" style="top:${i*3000}px"><div class="from">Careers Team</div><div class="sub">${s}</div><div class="h"></div><div class="b">${b}</div></div>`));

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
const slot=$('#slot');
const flow=(ws)=>{const p=el(slot,`<div style="position:absolute;left:0;top:0;width:${V?2420:2800}px;visibility:hidden">${ws.map(w=>`<span>${w}</span>`).join(' ')}</div>`);return p};
let words=[],BLINES=[];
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
 BLINES=[bars(lines,'#d4ff3a'),bars(zl,'#c3cbff')];
}
const note=(x,y,w,h,p)=>el(w1,`<div class="note" style="left:${x}px;top:${y}px;width:${w}px"><h3>${h}</h3>${p?`<p>${p}</p>`:''}</div>`);
const n1=note(...V?[240,1480,2430]:[1700,1480,2060],'This could be anyone.','Say which job you want, and what you’d bring to it.');
const n2=note(...V?[860,2040,1880]:[2560,2040,1480],'Don’t touch this.','Every date is there and in order.');
const n3=note(...V?[300,2520,2300]:[1500,2480,2460],V?'“Responsible for”<br>tells a reader nothing.':'“Responsible for” tells a reader nothing.','The good part is hiding at the end.');
const n4=el(w1,`<div class="note" style="left:${V?200:1500}px;top:${V?2520:2470}px;width:${V?2500:2620}px;height:${V?1230:800}px"><p style="margin:0;color:#aab4ff">Suggested wording</p><p style="font-size:${V?118:92}px;line-height:1.36;color:#fff;margin-top:26px;letter-spacing:-.022em">${AFT.join(' ')}</p><p style="position:absolute;left:84px;bottom:${V?300:92}px;margin:0;font-size:${V?84:64}px">No new facts. No invented numbers.</p><div class="btn" id="mk" style="right:84px;bottom:72px;width:${V?2328:900}px;height:${V?190:158}px;background:#d4ff3a;color:#0a0f2e;font-size:${V?92:72}px">Make the change</div></div>`);
const VIT=[['Clarity',3],['Evidence',2],['Structure',3],['Focus',2],['Chronology',4]];
const rub=el(w1,`<div id="rub" class="abs" style="left:${V?3500:4960}px;top:1080px;width:2500px"><h3>Five things,<br>scored out of four.</h3>${VIT.map(([n,s],i)=>`<div class="r" style="top:${560+i*330}px"><span>${n}</span>${[0,1,2,3].map(k=>`<div class="seg" style="left:${980+k*286}px">${k<s?'<u></u>':''}</div>`).join('')}<em>${s}/4</em></div>`).join('')}</div>`);
const CUR=`<svg viewBox="0 0 24 24"><path d="M5 2.6 19.4 12.2l-6.5 1.3 3.7 7-2.6 1.3-3.6-7.1L5 19.4Z" fill="#0a0f2e" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>`;
const cur=el(w1,`<div id="cur">${CUR}</div>`);

/* ---------- Jobs ---------- */
const w2=$('#w2');
const JOBS=[['Warehouse Supervisor','Bramlow & Co','On-site only'],['Senior Accountant','Tidewell Group','Different field'],['Operations Coordinator','Norrin Logistics','Abroad, on-site'],['Sales Executive','Peak & Partner','Different field'],['Customer Support Lead','Quillstone','Night shifts'],['Data Engineer','Mireth Systems','Different field'],['Operations Manager','Coldbrook Foods','Ten years asked for'],['Field Officer','Larkspur Energy','On-site only'],['Product Designer','Ostrava Studio','Different field'],['Procurement Officer','Greyfen Supply','Different field'],['Implementation Specialist','Parcelwise','Listing closed'],['Executive Assistant','Hollis & Dane','Different field'],['Operations Analyst','Verrity Health','Abroad, on-site'],
 ['Product Operations Lead','Ashgrove Labs','Fits your rules'],
 ['Payroll Officer','Tidewell Group','Different field'],['Community Manager','Quillstone','Contract, 6 weeks'],['Logistics Planner','Norrin Logistics','On-site only'],['QA Tester','Mireth Systems','Different field'],['Branch Manager','Coldbrook Foods','On-site only'],['Research Assistant','Verrity Health','Different field']];
const HIT=13,RH=290;
const rows=JOBS.map(([t,c,r],i)=>el(w2,`<div class="row" style="top:${i*RH}px"><b>${t}</b><s>${c} · ${i%3===2?'London':i%3?'Lagos or remote':'Lagos'}</s><q>${r}</q><q>${['Posted today','Posted yesterday','2 days ago','This week'][i*7%4]}</q></div>`));
const PX=V?-100:420,PY=HIT*RH-640;
const pane=el(w2,`<div id="pane" style="left:${PX}px;top:${PY}px">
 <div class="t" style="top:120px;font-size:68px;font-weight:600;color:#1a2afb"><span id="st1">Ready for your yes</span></div>
 <div class="t" style="top:226px;font-size:170px;font-weight:600;letter-spacing:-.045em">Product Operations Lead</div>
 <div class="t" style="top:452px;font-size:84px;color:#4b5172">Ashgrove Labs · Lagos or remote</div>
 <div class="abs" style="left:130px;right:130px;top:624px;height:3px;background:#dcdfec"></div>
 ${['Location and role checked','Written from your own CV','Nothing guessed'].map((c,i)=>`<div class="t ck" style="top:${700+i*136}px;font-size:84px"><svg width="70" height="70" viewBox="0 0 24 24" style="vertical-align:-8px;margin-right:36px"><path d="m4 12.6 5 5L20 6.8" fill="none" stroke="#1a2afb" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>${c}</div>`).join('')}
 <div id="acts"><div class="btn" id="ap" style="left:130px;top:1200px;width:1160px;height:224px;background:#d4ff3a;font-size:100px">Approve and send</div>
 <div class="btn" id="no" style="left:1340px;top:1200px;width:800px;height:224px;font-size:92px;font-weight:500;box-shadow:inset 0 0 0 4px #cfd4ea">Not this one</div></div>
 <div id="steps">${['Found','Prepared','Approved','Sent','Confirmed'].map((s,i)=>`<div class="abs stp" style="left:${130+i*492}px;top:1240px;width:468px"><div style="height:22px;border-radius:12px;background:#dfe2f2;overflow:hidden"><u style="display:block;height:100%;background:#1a2afb;transform-origin:0 0"></u></div><div style="margin-top:40px;font-size:76px;font-weight:550;letter-spacing:-.025em">${s}</div></div>`).join('')}</div>
 <div class="t" style="bottom:96px;font-size:54px;color:#7b81a0;letter-spacing:-.01em">Illustrative role</div></div>`);
const cur2=el(w2,`<div id="cur2">${CUR}</div>`);

/* ---------- Type cards ---------- */
const cards=[];
/* [in, out, size, lines, colour]; a word prefixed with ~ is dimmed */
const card=(a,b,size,lines,opt={})=>{let id=cards.length,n=0;
 const e=el($('#cards'),`<div class="card" style="font-size:${size*(V?.74:1)}px;${opt.css||''}">${lines.map(l=>`<div class="ln">${l.split(' ').map(w=>w==='@'?`<i>${LOGO('k'+id)}</i>`:`<i data-n="${n++}" style="${w[0]==='~'?'color:rgba(255,255,255,.5)':''}">${w.replace('~','')}&nbsp;</i>`).join('')}</div>`).join('')}</div>`);
 $$('.ln',e).forEach(l=>{const w=l.lastElementChild;w.innerHTML=w.innerHTML.replace(/&nbsp;$/,'')});
 cards.push({a,b,e,w:$$('i',e),st:opt.st??.32,...opt})};
card(8.1,11.7,V?96:104,['Nobody tells you why.']);
card(12,14.7,V?120:128,['@ does.'],{st:.5});
card(40.1,42,V?120:128,['Same work.'],{st:.5});
card(52.2,54.7,V?120:128,['Said properly.'],{st:.5});
card(55.1,58,V?100:104,V?['Then let Scout','do the hunting.']:['Then let Scout do the hunting.'],{st:.24});
card(71.2,73.7,V?120:128,['No yes, no send.'],{st:.42});
card(75.1,80.2,V?108:116,V?['Your CV talks','about you','when you’re not','in the room.']:['Your CV talks about you','when you’re not in the room.'],{st:.3});
card(80.4,83.4,V?108:116,V?['Find out what','it’s saying.']:['Find out what it’s saying.'],{st:.26});
const fin=el($('#cards'),`<div class="card"><div id="fl" style="width:${V?620:700}px;color:#fff">${LOGO('fin')}</div><div id="fu" style="font-size:${V?92:96}px;font-weight:600;margin-top:${V?96:84}px;letter-spacing:-.03em">drcv.ai</div><div id="fs" style="font-size:${V?44:42}px;font-weight:450;margin-top:26px;color:rgba(255,255,255,.78);letter-spacing:-.015em">An honest second opinion on your CV. Free, no sign-up.</div></div>`);
$('#fl .logo').style.cssText='width:100%;height:auto;transform:none;margin:0';
if(V)$('#fs').style.cssText+=';max-width:760px;line-height:1.35';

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
 {at:15,mv:0,x:1300,y:1500,s:.44,rx:44,ry:-10,rz:12,A:50,f:.02},
 {at:20.4,mv:4.6,x:1440,y:1500,s:.62,rx:20,ry:-11,rz:3,A:40,e:E.soft},
 {at:25.9,mv:1.9,x:1530,y:2060,s:.69,rx:18,ry:12,rz:-3,A:44},
 {at:30,mv:1.9,x:1440,y:2330,s:.63,rx:22,ry:-10,rz:2.4,A:40},
 {at:36,mv:2.6,x:4720,y:2150,s:.575,rx:7,ry:-9,rz:0,A:26},
 {at:41.5,mv:.2,x:1450,y:2620,s:.625,rx:14,ry:-9,rz:1.4,A:38},
 {at:48.2,mv:2.2,x:1440,y:2220,s:.64,rx:18,ry:9,rz:-2,A:38},
]:[
 {at:15,mv:0,x:2100,y:1500,s:.36,rx:46,ry:-14,rz:16,A:50,f:.02},
 {at:20.4,mv:4.6,x:V?2300:2600,y:1440,s:.585,rx:24,ry:-18,rz:4,A:42,e:E.soft},
 {at:25.9,mv:1.9,x:V?3250:3050,y:2090,s:.7,rx:20,ry:21,rz:-4,A:46},
 {at:30,mv:1.9,x:V?2500:2560,y:2330,s:.59,rx:26,ry:-15,rz:3,A:40},
 {at:36,mv:2.6,x:V?6150:4830,y:V?2150:2060,s:V?.36:.275,rx:7,ry:V?-6:-15,rz:0,A:26},
 {at:41.5,mv:.2,x:2660,y:2560,s:.57,rx:15,ry:-13,rz:1.6,A:40},
 {at:48.2,mv:2.2,x:V?2500:2560,y:2170,s:V?.6:.62,rx:20,ry:13,rz:-2.4,A:38},
]);
const mailCam=V?[path([{at:0,mv:0,x:1130,y:900,s:.62,rx:18,ry:-14,rz:3,A:46,vx:10}]),path([{at:3,mv:0,x:1130,y:3760,s:.64,rx:20,ry:14,rz:-4,A:46,vx:10}]),path([{at:6,mv:0,x:1130,y:6800,s:.63,rx:24,ry:-11,rz:4,A:46,vx:10}])]:[path([{at:0,mv:0,x:1960,y:600,s:.5,rx:20,ry:-24,rz:4,A:46,vx:22}]),path([{at:3,mv:0,x:1280,y:3560,s:.56,rx:24,ry:23,rz:-5,A:48,vx:20}]),path([{at:6,mv:0,x:1750,y:6580,s:.52,rx:32,ry:-15,rz:5,A:46,vx:24}])];
const HY=HIT*RH+RH/2;
const jobs=path(V?[
 {at:58,mv:0,x:1150,y:HY-1300,s:.56,rx:46,ry:-7,rz:12,A:50,f:0},
 {at:62.6,mv:4.4,x:1250,y:HY,s:.63,rx:28,ry:-9,rz:5,A:42,e:E.soft},
 {at:66,mv:2.2,x:PX+1350,y:PY+880,s:.545,rx:9,ry:-9,rz:1,A:32},
 {at:71,mv:3.4,x:PX+1350,y:PY+845,s:.555,rx:6,ry:6,rz:-.6,A:32,e:E.soft},
]:[
 {at:58,mv:0,x:1750,y:HY-1300,s:.5,rx:48,ry:-8,rz:16,A:50,f:0},
 {at:62.6,mv:4.4,x:V?1800:1930,y:HY,s:V?.5:.53,rx:32,ry:-15,rz:8,A:42,e:E.soft},
 {at:66,mv:2.2,x:PX+1350,y:PY+880,s:V?.56:.52,rx:9,ry:-11,rz:1,A:32},
 {at:71,mv:3.4,x:PX+1350,y:PY+840,s:V?.58:.545,rx:6,ry:7,rz:-.6,A:32,e:E.soft},
]);

const show=(e,o)=>{e.style.opacity=o;e.style.visibility=o<=.001?'hidden':'visible'};
const lift=(e,u,z=150)=>{show(e,cl(u*1.6));e.style.transform=`translate3d(0,${(1-u)*120}px,${z*u}px) rotateX(${(1-u)*-14}deg)`};
const vis=(e,on)=>e.style.display=on?'block':'none';
let ready=false;

window.seek=t=>{
 if(!ready){buildWords();ready=true}
 const b=t/BT;let g=[0,0,0],lamp=[W/2,H/2,W,H,0,0],hal=.03,vg=.35,gr=2.1;
 const cardOn=(x,y)=>b>=x&&b<y;
 /* mail */
 const m=b<3?0:b<6?1:b<8?2:-1;vis(w0,m>=0);
 if(m>=0){const c=mailCam[m](b),md=b-[0,3,6][m];c.s*=1+.022*md;c.ry+=[2.1,-2.1,1.8][m]*md;c.rx-=.9*md;c.f=.05*(1-pr(b,[0,3,6][m],1.1))*(m?1:.4);g=setCam(w0,c);mails.forEach((e,i)=>vis(e,i===m));
  const out=m===2?pr(b,7.35,.65,E.in):0;lamp=[W*(m===1?.42:.5),H*.52,W*.62,H*.95,1,.10*(1-out)];if(V){lamp[0]=W*.5;lamp[2]=W*.95;lamp[3]=H*.62}lamp[2]*=1-out*.8;lamp[3]*=1-out*.8;if(out)lamp[4]=1;w0.style.opacity=1-out}
 /* paper */
 const pOn=(b>=14.9&&b<40)||(b>=42&&b<52);vis(w1,pOn);
 if(pOn){const c=paper(b);
  const rev=pr(b,15,4.6,E.soft);if(b<20)c.f=mix(.09,0,pr(b,15,3));
  g=setCam(w1,c);
  let L=project(c,c.x,c.y),R=[W*.60,H*.86],amb=.075;const vx1=V?1440:2500;if(V)R=[W*1.0,H*.62];
  if(b<20){const q=project(c,mix(-900,vx1,rev),mix(300,1450,rev));L=q;R=V?[mix(W*.3,W,rev),mix(H*.3,H*.62,rev)]:[mix(W*.16,W*.6,rev),mix(H*.42,H*.86,rev)]}
  if(b>=33.4&&b<40){const u=pr(b,33.4,2.6,E.soft);R=[mix(W*.6,W*.95,u),mix(H*.86,H*1.2,u)];amb=mix(.075,.12,u)}
  if(b>=42){R=V?[W*1.1,H*.75]:[W*.72,H*1.0];const u=pr(b,47.4,2.4,E.soft);R=[mix(R[0],W*.95,u),mix(R[1],H*1.4,u)]}
  const out=b<40?pr(b,39.5,.5,E.in):pr(b,51.5,.5,E.in),inn=b>=42?pr(b,42,.7):1;
  w1.style.opacity=(1-out)*inn;
  lamp=[L[0],L[1],R[0],R[1],1,amb];
  const h=(e,a,d,col)=>{e.style.backgroundImage=`linear-gradient(${col},${col})`;e.style.backgroundSize=`${100*pr(b,a,d,E.soft)}% 78%`};
  h($('#h1'),19.9,1.7,'#d4ff3a');h($('#h2'),25.7,1,'#c3cbff');
  lift(n1,pr(b,21.2,1.5)*(1-pr(b,24.2,.8,E.in)));
  lift(n2,pr(b,26.5,1.4)*(1-pr(b,28.3,.8,E.in)));
  lift(n3,pr(b,31,1.5)*(1-pr(b,33.7,.8,E.in)));
  /* rubric */
  const ru=b>=33.5&&b<40;show(rub,ru?pr(b,34.4,1.6):0);rub.style.transform='translate3d(0,0,90px)';
  if(ru)$$('.r',rub).forEach((r,i)=>{const a=35+i*.5;const o=pr(b,a-.4,1);r.style.opacity=o;r.style.transform=`translateY(${(1-o)*70}px)`;
   const dim=i===1?1:mix(1,.34,pr(b,38.2,.9,E.soft));r.style.opacity=o*dim;
   $$('u',r).forEach((u,k)=>{u.style.transform=`scaleX(${pr(b,a+k*.17,.6,E.out)})`;u.style.background=i===1&&b>38.2?'#d4ff3a':'#eef0ff'})});
  /* the change */
  lift(n4,b>=42?pr(b,42.5,1.4)*(1-pr(b,46.7,.7,E.in)):0,170);
  const press=pr(b,45.75,.2,E.soft)*(1-pr(b,46.05,.4));$('#mk').style.transform=`scale(${1-.05*press})`;
  const cu=pr(b,43.5,2,E.io);show(cur,b>=42?pr(b,43.4,.5)*(1-pr(b,46.6,.4)):0);
  cur.style.transform=`translate3d(${V?mix(2900,1720,cu):mix(4350,3500,cu)}px,${V?mix(4400,3570,cu):mix(3700,3085,cu)}px,240px) scale(${1-.1*press})`;
  const MO=47,mv=i=>pr(b,MO+.55+i*.07,2.1,E.io);
  const hlB=b<42?pr(b,29.7,1.5,E.soft):1;
  BLINES[0].forEach((l,i,a)=>{const n=a.length;l.style.transform=`scaleX(${cl(hlB*n-i)})`;l.style.opacity=1-pr(b,MO,.8,E.soft)});
  BLINES[1].forEach((l,i,a)=>{const n=a.length,q=pr(b,MO+3.2,1.1,E.soft);l.style.transform=`scaleX(${cl(q*n-i)})`;l.style.opacity=1-pr(b,MO+4,1,E.soft)*.0});
  words.forEach((w,q)=>{const s=w.e.style;
   if(w.k==='cut'){const u=pr(b,MO+.1+w.i*.035,.9,E.soft);s.left=w.a.x+'px';s.top=w.a.y+'px';s.opacity=1-u;s.filter=u>0&&u<1?`blur(${u*16}px)`:'none';s.transform=`translateY(${-50*u}px)`}
   else if(w.k==='add'){const u=pr(b,MO+2.35+w.j*.075,1);s.left=w.z.x+'px';s.top=w.z.y+'px';s.opacity=u;s.filter=u>0&&u<1?`blur(${(1-u)*14}px)`:'none';s.transform=`translateY(${(1-u)*46}px)`}
   else{const u=mv(w.j);s.left=mix(w.a.x,w.z.x,u)+'px';s.top=mix(w.a.y,w.z.y,u)-Math.sin(Math.PI*u)*(/^questions/.test(w.a.t)?0:24)+'px';
    const differs=w.a.t!==w.z.t;s.opacity=w.k==='moveIn'?cl(u*3-1.5):differs?1-cl(u*3-1.5):1}});
 }
 /* jobs */
 const jOn=b>=58&&b<71;vis(w2,jOn);
 if(jOn){const c=jobs(b);if(b<60)c.f=mix(.07,0,pr(b,58,2));g=setCam(w2,c);
  const L=project(c,c.x,c.y),inn=pr(b,58,.8),out=pr(b,70.5,.5,E.in),pn=pr(b,64.2,1.7);w2.style.opacity=inn*(1-out);
  lamp=[L[0],L[1],W*mix(.62,.85,pn),H*mix(.9,1.25,pn),1,.13];
  const sc=pr(b,58,4.6,bez(.2,.7,.1,1)),off=(1-sc)*2600;
  rows.forEach((r,i)=>{r.style.transform=`translateY(${off}px)`;const a=60.4+i*.12,u=pr(b,a,.7,E.soft),h=i===HIT;
   r.style.opacity=h?1:mix(.95,.2,u);const q=r.children[2];r.children[3].style.opacity=.5*(1-cl(u*2));q.style.opacity=cl(u*2-1);q.style.color=h?'#d4ff3a':'rgba(255,255,255,.75)';
   if(h){const v=pr(b,62.3,1);r.style.background=`linear-gradient(90deg,rgba(70,90,255,${.42*v}),rgba(40,56,220,${.18*v}))`;r.style.borderColor=`rgba(140,155,255,${mix(.14,.6,v)})`}});
  show(pane,cl(pn*1.7));pane.style.transform=`translate3d(0,${(1-pn)*420}px,${200*pn}px) rotateX(${(1-pn)*-24}deg)`;
  $$('.ck',pane).forEach((k,i)=>{const u=pr(b,65.2+i*.3,1);k.style.opacity=u;k.style.transform=`translateX(${(1-u)*50}px)`;$('path',k).style.cssText=`stroke-dasharray:26;stroke-dashoffset:${26*(1-pr(b,65.4+i*.3,.8,E.soft))}`});
  const CK=67.6,press=pr(b,CK-.15,.18,E.soft)*(1-pr(b,CK+.12,.35)),dn=pr(b,CK+.4,.6,E.soft);
  $('#ap').style.transform=`scale(${1-.045*press})`;show($('#acts'),1-dn);
  const cu=pr(b,65.7,1.7,E.io);show(cur2,pr(b,65.6,.5)*(1-pr(b,CK+.5,.5)));
  cur2.style.transform=`translate3d(${PX+mix(2700,880,cu)}px,${PY+mix(2200,1320,cu)}px,280px) scale(${1-.1*press})`;
  $$('.stp').forEach((s,i)=>{const a=CK+.6+i*.38,o=pr(b,CK+.6+i*.06,.7);show(s,o);s.style.transform=`translateY(${(1-o)*40}px)`;$('u',s).style.transform=`scaleX(${pr(b,a,.55,E.soft)})`;s.lastChild.style.color=pr(b,a,.3)>.5?'#0a0f2e':'#a7adc6'});
  $('#st1').textContent=b<CK+.4?'Ready for your yes':b<CK+.6+3*.38?'You said yes':b<CK+.6+4*.38+.3?'Sent through the employer’s form':'Submission confirmed';
 }
 /* background glow behind cards */
 const gl=$('#glow');gl.style.background=b<74?`radial-gradient(60% 62% at 50% 112%,rgba(30,48,255,${(b>=8&&b<15||b>=40&&b<42||b>=52&&b<58||b>=71)?.42:.0}),rgba(8,12,60,0) 100%)`:'none';
 /* cobalt */
 const ln=$('#line'),lu=pr(b,73.7,.6,E.soft),op=pr(b,74.15,1.1,E.io);
 show($('#cob'),b>=74.1?1:0);$('#cob').style.clipPath=`inset(${50*(1-op)}% 0 ${50*(1-op)}% 0)`;
 show(ln,b>=73.7&&b<74.6?1-pr(b,74.2,.35):0);ln.style.cssText+=`;left:${W/2*(1-lu)}px;width:${W*lu}px;top:${H/2-1.5}px;height:3px;background:#8b98ff;box-shadow:0 0 26px 6px rgba(70,90,255,.9),0 0 90px 24px rgba(40,60,255,.6)`;
 if(b>=74){vg=.22;hal=.05}
 /* type */
 cards.forEach(c=>{const on=b>=c.a-.05&&b<c.b;c.e.style.display=on?'flex':'none';if(!on)return;
  const o=pr(b,c.b-.45,.45,E.in);c.e.style.transform=`scale(${1+.012*(b-c.a)/(c.b-c.a)+.02*o})`;c.e.style.opacity=1-o;c.e.style.filter=o>0?`blur(${o*10}px)`:'none';
  c.w.forEach((w,i)=>{const u=pr(b,c.a+i*c.st,1.25);w.style.opacity=u;w.style.transform=`translateY(${(1-u)*34}px)`;w.style.filter=u<1?`blur(${(1-u)*12}px)`:'none'})});
 fin.style.display=b>=83.7?'flex':'none';
 if(b>=83.7){[['#fl',83.8],['#fu',84.9],['#fs',85.5]].forEach(([s,a])=>{const u=pr(b,a,1.6),e=$(s);e.style.opacity=u;e.style.transform=`translateY(${(1-u)*36}px)`;e.style.filter=u<1?`blur(${(1-u)*10}px)`:'none'})}
 return[...g,...lamp,hal,vg,gr].map(x=>+x.toFixed(6)).join(' ')};
/* Beats where things travel fast enough to need a sampled shutter */
const FAST=[[15.5,20.4],[24,26],[28,30],[33.4,36.3],[43.5,45.5],[46.2,50.2],[58,62.7],[63.8,67.4],[67.9,71],[74,75.4]];
window.isFast=t=>FAST.some(([a,b])=>t/BT>=a&&t/BT<=b);window.DUR=END*BT;window.fontsOK=document.fonts.load('500 40px Onest').then(()=>document.fonts.load('600 40px Onest')).then(()=>document.fonts.ready).then(()=>1);
if(!navigator.webdriver&&location.hash!=='#r'){const s=performance.now();fontsOK.then(()=>{(function f(){seek(((performance.now()-s)/1000)%DUR);requestAnimationFrame(f)})()})}
