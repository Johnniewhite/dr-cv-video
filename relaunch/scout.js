/* Scout by DR CV: the form you already filled in, filled in for you. Nothing goes without a yes. */

/* ---------- Forms: what applying feels like ---------- */
const w0=$('#w0'),CUTS=[0,1.5,3,5];
const fld=n=>`<div class="fl">${n} *</div><div class="fi"></div>`;
const FORMS=[
 `<div class="top">Apply for this role</div><div class="h"></div><div class="q" style="font-size:270px;line-height:1.1"><strong>Upload your CV</strong></div><div class="box">Alex-Morgan-CV.pdf<em>Uploaded</em></div>`,
 `<div class="top">Work history</div><div class="h"></div><div class="q">Thank you. Now please <strong><span style="white-space:nowrap">re-enter</span> your work history.</strong></div>${fld('Job title')}${fld('Employer')}${fld('Start date')}`,
 `<div class="top">Do not refresh this page</div><div class="h"></div><div class="q" style="font-size:330px;line-height:1.1"><strong>Page 2 of 9</strong></div><div class="bar">${[...Array(9)].map((_,i)=>`<i class="${i<2?'on':''}"></i>`).join('')}</div>`];
const forms=FORMS.map((f,i)=>el(w0,`<div class="form" style="top:${i*3000}px;${V?'':`width:${[2250,2600,2300][i]}px`}">${f}</div>`));

/* ---------- Jobs (every employer here is made up) ---------- */
const w2=$('#w1');
const JOBS=[['Warehouse Supervisor','Bramlow & Co','On-site only'],['Senior Accountant','Tidewell Group','Different field'],['Operations Coordinator','Norrin Logistics','Abroad'],['Sales Executive','Peak & Partner','Different field'],['Customer Support Lead','Quillstone','Night shifts'],['Data Engineer','Mireth Systems','Different field'],['Operations Manager','Coldbrook Foods','Ten years asked'],['Field Officer','Larkspur Energy','On-site only'],['Product Designer','Ostrava Studio','Different field'],['Procurement Officer','Greyfen Supply','Different field'],['Implementation Lead','Parcelwise','Listing closed'],['Executive Assistant','Hollis & Dane','Different field'],['Operations Analyst','Verrity Health','Abroad'],
 ['Product Operations Lead','Ashgrove Labs','Fits your rules'],
 ['Payroll Officer','Tidewell Group','Different field'],['Community Manager','Quillstone','Six weeks only'],['Logistics Planner','Norrin Logistics','On-site only'],['QA Tester','Mireth Systems','Different field'],['Branch Manager','Coldbrook Foods','On-site only'],['Research Assistant','Verrity Health','Different field']];
const HIT=13,RH=290;
const rows=JOBS.map(([t,c,r],i)=>el(w2,`<div class="row" style="top:${i*RH}px"><b>${t}</b><s>${c} · ${i===HIT?'Lagos or remote':['Lagos','Remote','London'][i%3]}</s><q>${r}</q><q style="color:rgba(255,255,255,.55)">${['Posted today','Posted yesterday','2 days ago','This week'][i*7%4]}</q></div>`));

/* ---------- The application, filling itself in ---------- */
const PW=V?2120:2700,PHt=V?2080:1930,PX=V?190:400,PY=HIT*RH-560,BY=V?1720:1560,BW=V?1060:1180;
const FD=[['Full name','Alex Morgan',650],['Current role','Operations Associate, Northline Studio',900],['Relevant experience','Worked with the support team to turn recurring customer questions into a clearer setup guide.',1150]];
const pane=el(w2,`<div id="pane" style="left:${PX}px;top:${PY}px;width:${PW}px;height:${PHt}px">
 <div class="t" style="top:112px;font-size:70px;font-weight:600;color:#1a2afb">Written from your own CV</div>
 <div class="t" style="top:206px;font-size:${V?158:168}px;font-weight:600;letter-spacing:-.045em">Product Operations Lead</div>
 <div class="t" style="top:424px;font-size:80px;color:#4b5172;letter-spacing:-.02em">Ashgrove Labs · Lagos or remote</div>
 <div class="t" style="left:auto;right:130px;top:116px;font-size:62px;color:#5b6184;letter-spacing:-.01em">Illustrative role</div>
 ${FD.map(([l,v,y],i)=>`<div class="fd" style="top:${y}px;height:${i<2?214:V?456:336}px"><span>${l}</span><p>${v.split(' ').map(w=>`<i>${w}</i>`).join(' ')}</p><u></u></div>`).join('')}
 <div class="btn" id="no" style="left:${130+BW+44}px;top:${BY}px;width:${V?756:800}px;height:236px;font-size:92px;font-weight:500;box-shadow:inset 0 0 0 4px #cfd4ea">Not this one</div>
 <div class="abs" id="fl2" style="background:#d4ff3a"></div>
 <div class="btn" id="ap" style="left:130px;top:${BY}px;width:${BW}px;height:236px;background:#d4ff3a;font-size:${V?100:108}px">Approve and send</div>
</div>`);
const FW=FD.map((_,i)=>$$('i',$$('.fd',pane)[i]));
const cur=el(w2,`<div id="cur"><svg viewBox="0 0 24 24"><path d="M5 2.6 19.4 12.2l-6.5 1.3 3.7 7-2.6 1.3-3.6-7.1L5 19.4Z" fill="#0a0f2e" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg></div>`);

/* ---------- Type ---------- */
card(5,8,V?160:196,V?['You’ve got','better things','to do.']:['You’ve got','better things to do.'],{st:.22});
card(8,10,V?160:200,['# doesn’t.'],{st:.4});
card(24,28,V?200:210,['You say yes.','It sends.'],{st:.3,css:'color:#0a0f2e;font-weight:550;'});
card(28,32,V?176:176,V?['The job hunt,','minus the','*hunting.']:['The job hunt,','minus the *hunting.'],{st:.26});
const fin=el($('#cards'),`<div class="card"><div id="fl" style="width:${V?800:860}px;color:#fff">${SCOUT('fin')}</div><div id="by" style="font-size:${V?58:56}px;margin-top:${V?52:44}px">by ${LOGO('by')}</div><div id="fu" style="font-size:${V?104:108}px;font-weight:600;margin-top:${V?120:92}px;letter-spacing:-.03em">drcv.ai/scout</div><div id="fs" style="font-size:${V?50:46}px;font-weight:450;margin-top:26px;color:rgba(255,255,255,.8);letter-spacing:-.015em">Free to search and prepare.${V?'<br>':' '}No payment card.</div></div>`);
$('#fl .logo').style.cssText='width:100%;height:auto;transform:none;margin:0';
if(V)$('#fs').style.cssText+=';max-width:760px;line-height:1.35';

/* ---------- Camera ---------- */
const HY=HIT*RH+RH/2,BX=PX+130+BW/2,BYc=PY+BY+118;
const jobs=path(V?[
 {at:10,mv:0,x:1150,y:HY-1500,s:.58,rx:46,ry:-8,rz:12,A:48},
 {at:13.2,mv:3.2,x:1250,y:HY,s:.66,rx:24,ry:-9,rz:4,A:42,e:E.out},
 {at:16.2,mv:1.8,x:PX+PW/2,y:PY+1020,s:.70,rx:9,ry:-9,rz:1,A:32},
 {at:19.6,mv:3,x:PX+PW/2,y:PY+1060,s:.725,rx:5,ry:5,rz:-.6,A:30,e:E.soft},
 {at:22.4,mv:2,x:PX+PW/2-120,y:PY+BY-60,s:.86,rx:9,ry:-6,rz:.8,A:34},
 {at:24.1,mv:1.1,x:BX,y:BYc,s:1.5,rx:0,ry:0,rz:0,A:10,e:E.in},
]:[
 {at:10,mv:0,x:1850,y:HY-1500,s:.50,rx:48,ry:-10,rz:12,A:50},
 {at:13.2,mv:3.2,x:1890,y:HY,s:.545,rx:26,ry:-13,rz:5,A:44,e:E.out},
 {at:16.2,mv:1.8,x:PX+PW/2,y:PY+900,s:.55,rx:11,ry:-13,rz:1.4,A:34},
 {at:19.6,mv:3,x:PX+PW/2,y:PY+1130,s:.63,rx:7,ry:7,rz:-.8,A:32,e:E.soft},
 {at:22.4,mv:2,x:PX+1130,y:PY+BY-40,s:.92,rx:12,ry:-9,rz:1.4,A:38},
 {at:24.1,mv:1.1,x:BX,y:BYc,s:1.6,rx:0,ry:0,rz:0,A:10,e:E.in},
]);
const formCam=V?[path([{at:0,mv:0,x:1120,y:560,s:.70,rx:16,ry:-14,rz:3,A:46}]),path([{at:1.5,mv:0,x:1120,y:3820,s:.68,rx:18,ry:14,rz:-3,A:46}]),path([{at:3,mv:0,x:1130,y:6520,s:.665,rx:16,ry:-12,rz:2,A:44}])]
 :[path([{at:0,mv:0,x:1150,y:540,s:.72,rx:18,ry:-18,rz:4,A:48}]),path([{at:1.5,mv:0,x:1140,y:3600,s:.665,rx:20,ry:17,rz:-4,A:48}]),path([{at:3,mv:0,x:1160,y:6470,s:.735,rx:18,ry:-15,rz:3,A:46}])];

const CK=23;
window.seek=t=>{
 const b=t/BT;let g=[0,0,0],lamp=[W/2,H/2,W,H,0,0],hal=.03,vg=.35,gr=2.1;
 /* forms: three cuts on 0, 1.5 and 3 */
 const m=b<5?(b<1.5?0:b<3?1:2):-1;vis(w0,m>=0);
 if(m>=0){const c=formCam[m](b),md=b-CUTS[m],u=pr(b,CUTS[m]-(m?0:.35),1.5,bez(.1,.8,.2,1));
  c.s*=.86+.14*u+.03*md;c.ry+=[-9,9,-8][m]*(1-u)+[2.4,-2.4,2][m]*md;c.rx+=8*(1-u);c.x+=[-1,1,-1][m]*260*(1-u);g=setCam(w0,c);forms.forEach((e,i)=>vis(e,i===m));
  lamp=[W*.5,H*.5,W*(V?.95:.72),H*(V?.62:1),1,.12]}
 /* jobs and the application */
 const jOn=b>=10&&b<24.4;vis(w2,jOn);
 if(jOn){const c=jobs(b),pn=pr(b,14.5,1.5),fl=pr(b,CK+.02,1,E.lin);g=setCam(w2,c);
  const L=project(c,c.x,c.y);lamp=[L[0],L[1],W*mix(V?1:.72,V?1.15:.9,pn),H*mix(V?.6:.95,V?.8:1.25,pn),1-cl(fl*1.4),.13];
  const off=(1-pr(b,9.2,3.8,bez(.22,.5,.16,1)))*2700;
  rows.forEach((r,i)=>{const h=i===HIT,u=pr(b,10.5+i*.12,.45,E.soft),q=r.children[2];r.style.transform=`translateY(${off}px)`;
   r.style.opacity=h?1:mix(1,.42,u)*mix(1,.45,pn);const v0=h?pr(b,12.9,.5,E.lin):u;r.children[3].style.opacity=1-cl(v0*2);q.style.opacity=cl(v0*2-1);q.style.color=h?'#d4ff3a':'rgba(255,255,255,.8)';
   if(h){const v=pr(b,13,.7);r.style.background=`linear-gradient(90deg,rgba(60,80,255,${.62*v}),rgba(40,56,240,${.36*v}))`;r.style.borderColor=`rgba(140,155,255,${mix(.14,.6,v)})`}});
  show(pane,cl(pn*1.8));pane.style.transform=`translate3d(0,${(1-pn)*460}px,${160*pn}px) rotateX(${(1-pn)*-26}deg)`;
  const F0=[15.7,16.7,17.7],st=[.1,.13,.1];
  $$('.fd u',pane).forEach((u,i)=>u.style.transform=`scaleX(${pr(b,F0[i],FW[i].length*st[i]+.35,E.soft)})`);
  FW.forEach((ws,i)=>ws.forEach((w,k)=>w.style.opacity=b>=F0[i]+k*st[i]?1:0));
  const press=pr(b,CK-.12,.12,E.soft)*(1-pr(b,CK,.4)),hov=pr(b,21.9,.5,E.soft);
  $('#ap').style.background=b>CK+.02?'none':'#d4ff3a';$('#ap').style.transform=`scale(${1+.02*hov-.07*press})`;$('#ap').style.color=`rgba(10,15,46,${1-pr(b,CK+.12,.45,E.soft)})`;
  const cu=pr(b,20.4,1.8,E.io);show(cur,pr(b,20.4,.4)*(1-pr(b,CK+.1,.3)));
  cur.style.transform=`translate3d(${mix(PX+PW-300,PX+130+BW*.72,cu)}px,${mix(PY+PHt+300,PY+BY+120,cu)}px,230px) scale(${1-.12*press})`;
  /* the yes grows until it is the whole room */
  const F=$('#fl2'),gr1=(Math.exp(5*fl)-1)/(Math.exp(5)-1)*5200;show(F,b>=CK+.02?1:0);
  F.style.left=130-gr1+'px';F.style.top=BY-gr1+'px';F.style.width=BW+2*gr1+'px';F.style.height=236+2*gr1+'px';F.style.borderRadius=200+gr1*.7+'px'}
 $('#glow').style.background=b>=5&&b<10?'radial-gradient(60% 62% at 50% 112%,rgba(30,48,255,.42),rgba(8,12,60,0) 100%)':'none';
 show($('#lim'),b<28?pr(b,23.95,.3,E.soft):0);show($('#cob'),b>=28?1:0);if(b>=23.95){vg=b<28?.16:.22;hal=b<28?.02:.05}
 drawCards(b);
 fin.style.display=b>=32?'flex':'none';
 if(b>=32)[['#fl',31.85],['#by',32.4],['#fu',33],['#fs',33.6]].forEach(([s,a])=>{const u=pr(b,a,1.2),e=$(s);e.style.opacity=u;e.style.transform=`translateY(${(1-u)*36}px)`;e.style.filter=u<1?`blur(${(1-u)*10}px)`:'none'});
 return[...g,...lamp,hal,vg,gr].map(x=>+x.toFixed(6)).join(' ')};
FAST=[[0,.9],[1.5,2.4],[3,3.9],[10,13],[14.4,16.4],[20.4,22.5],[22.9,24.2]];
