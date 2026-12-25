/* Every texture the storm needs: node art.js outdir */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync,execFile}=require('child_process');
(async()=>{const o=process.argv[2],b=await chromium.launch({args:['--allow-file-access-from-files']});
 const pg=async(w,h,s)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});await p.goto('file://'+path.join(__dirname,'art.html'));await p.evaluate(()=>document.fonts.load('600 40px Onest').then(()=>document.fonts.ready).then(()=>1));return p};
 const raw=(f,fmt,vf)=>new Promise((y,n)=>execFile('ffmpeg',['-v','error','-y','-i',f,...(vf?['-vf',vf]:[]),'-f','rawvideo','-pix_fmt',fmt,f.replace('.png','.raw')],e=>e?n(e):y()));
 const R=[];const p=await pg(1000,1414,.9);
 for(let k=0;k<24;k++){await p.evaluate(k=>other(k),k);R.push(await p.evaluate(()=>rects()));const f=`${o}/cv${k}.png`;await p.screenshot({path:f});await raw(f,'rgb24','scale=704:1000:flags=area')}
 const q=await pg(1000,1414,3);await q.evaluate(()=>hero());R.push(await q.evaluate(()=>rects()));await q.screenshot({path:`${o}/hero.png`});await raw(`${o}/hero.png`,'rgb24');
 fs.writeFileSync(`${o}/rects.raw`,Buffer.from(new Float32Array(R.flat()).buffer));if(R.flat().length!=200)throw Error('rects '+R.map(r=>r.length));
 const F=144;await Promise.all([0,1,2,3].map(async w=>{const q=await pg(1000,1414,3);await q.evaluate(()=>hero());for(let i=w;i<F;i+=4){await q.evaluate(s=>review(s),i/60);const f=`${o}/rw${String(i).padStart(3,'0')}.png`;await q.screenshot({path:f,clip:{x:40,y:280,width:920,height:460}});if(i%16==0)fs.copyFileSync(f,`${o}/view${String(i).padStart(3,'0')}.png`);await raw(f,'rgb24');fs.unlinkSync(f)}}));
 const T=[['t1v','So is\neveryone\nelse.',430,2000,1350],['t2v','One of\nthem is\nyours.',430,1700,1350],['t1','So is\neveryone else.',430,2600,900],['t2','One of them\nis yours.',430,2400,900],['t3','An honest second opinion.',200,2600,260],['t4','drcv.ai',200,900,260]];
 for(const[n,t,px,w,h]of T){const r=await pg(w,h,1);await r.evaluate(([t,px])=>big(t,px),[t,px]);const f=`${o}/${n}.png`;await r.screenshot({path:f});await raw(f,'gray');await r.close()}
 await b.close();console.log('art ok')})();
