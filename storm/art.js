/* Renders every texture the storm needs: node art.js outdir [fps] */
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
(async()=>{const o=process.argv[2],b=await chromium.launch({args:['--allow-file-access-from-files']});
 const pg=async(w,h,s)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});await p.goto('file://'+path.join(__dirname,'art.html'));await p.evaluate(()=>document.fonts.load('600 40px Onest').then(()=>document.fonts.ready).then(()=>1));return p};
 const raw=(f,w,h,fmt)=>{execFileSync('ffmpeg',['-v','error','-y','-i',f,'-f','rawvideo','-pix_fmt',fmt,f.replace('.png','.raw')]);fs.unlinkSync(f)};
 const p=await pg(1000,1414,.72);for(let k=0;k<8;k++){await p.evaluate(k=>cv(k),k);const f=`${o}/cv${k}.png`;await p.screenshot({path:f});execFileSync('ffmpeg',['-v','error','-y','-i',f,'-vf','scale=704:1000','-f','rawvideo','-pix_fmt','rgb24',`${o}/cv${k}.raw`])}
 const q=await pg(1000,1414,3);await q.evaluate(()=>cv(0));await q.screenshot({path:`${o}/hero.png`});await q.screenshot({path:`${o}/hero_view.png`});raw(`${o}/hero.png`,3000,4242,'rgb24');
 for(let i=0;i<=54;i++){await q.evaluate(s=>rewrite(s),i/30);const f=`${o}/rw${String(i).padStart(3,'0')}.png`;await q.screenshot({path:f,clip:{x:60,y:320,width:880,height:150}});if(i%9==0)fs.copyFileSync(f,`${o}/view${i}.png`);raw(f,2640,450,'rgb24')}
 const T=[['t1v','So is\neveryone\nelse.',430,2000,1350],['t2v','One of\nthem is\nyours.',430,1700,1350],['t1','So is\neveryone else.',430,2600,900],['t2','One of them\nis yours.',430,2400,900],['t3','An honest second opinion.',200,2600,260],['t4','drcv.ai',200,900,260]];
 for(const[n,t,px,w,h]of T){const r=await pg(w,h,1);await r.evaluate(([t,px])=>big(t,px),[t,px]);const f=`${o}/${n}.png`;await r.screenshot({path:f});raw(f,w,h,'gray');await r.close()}
 await b.close();console.log('art ok')})();
