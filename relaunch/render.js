/* node render.js <out> [w h fps sub start end] ; stills: node render.js --stills "b1,b2,.." outdir [w h] */
const {chromium}=require('playwright'),{spawn,execFileSync}=require('child_process'),fs=require('fs'),os=require('os'),path=require('path');
const POST=process.env.POST||path.join(__dirname,'post'),URL='file://'+path.join(__dirname,process.env.FILM||'film.html')+'#r';
const open=async(w,h)=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--force-color-profile=srgb']});const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>console.error('PAGE',e.message));await p.goto(URL);await p.evaluate(()=>fontsOK);const c=await p.context().newCDPSession(p);
 const shot=async()=>Buffer.from((await c.send('Page.captureScreenshot',{format:'png',optimizeForSpeed:true})).data,'base64');return{b,p,shot}};
const write=(s,d)=>new Promise(r=>s.write(d)?r():s.once('drain',r));
(async()=>{const a=process.argv.slice(2);
 if(a[0]==='--stills'){const w=+a[3]||1920,h=+a[4]||1080;fs.mkdirSync(a[2],{recursive:true});const o=await open(w,h);
  for(const x of a[1].split(',')){const l=await o.p.evaluate(b=>seek(b*BT),+x);const f=path.join(a[2],x.padStart(6,'0'));fs.writeFileSync(f+'.png',await o.shot());fs.writeFileSync(f+'.txt','1 '+l+'\n');
   execFileSync('sh',['-c',`ffmpeg -v error -i ${f}.png -f rawvideo -pix_fmt rgb24 - | ${POST} ${w} ${h} 1 ${f}.txt 0 | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${w}x${h} -i - -q:v 2 ${f}.jpg`])}
  await o.b.close();return}
 const out=a[0],w=+a[1]||1920,h=+a[2]||1080,fps=+a[3]||60,S=+a[4]||2,t0=+a[5]||0,o=await open(w,h),t1=a[6]?+a[6]:await o.p.evaluate(()=>DUR);
 const f0=Math.round(t0*fps),f1=Math.round(t1*fps),pf=out+'.params';fs.writeFileSync(pf,'');
 const fd=fs.openSync(pf,'a');const sh=spawn('sh',['-c',`ffmpeg -v error -f image2pipe -c:v png -framerate ${fps*S} -i - -f rawvideo -pix_fmt rgb24 - | ${POST} ${w} ${h} ${S} ${pf} ${f0} | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${w}x${h} -r ${fps} -i - -c:v libx264 -preset veryfast -crf 8 -pix_fmt yuv444p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv ${out}`],{stdio:['pipe','inherit','inherit']});
 const T=Date.now();for(let f=f0;f<f1;f++){const [l,q]=await o.p.evaluate(t=>[seek(t),isFast(t)],(f+.25)/fps),n=q?S:1;fs.writeSync(fd,n+' '+l+'\n');for(let s=0;s<n;s++){if(n>1)await o.p.evaluate(t=>{seek(t)},(f+(s+.5)/n*.5)/fps);await write(sh.stdin,await o.shot())}
  if((f-f0)%60===59)console.log(out,f-f0+1,'/',f1-f0,((Date.now()-T)/(f-f0+1)).toFixed(0)+'ms/f')}
 sh.stdin.end();await new Promise(r=>sh.on('close',r));await o.b.close();console.log('done',out)})().catch(e=>{console.error(e);process.exit(1)});
