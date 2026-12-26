import sys,json,numpy as np; from kokoro_onnx import Kokoro; import soundfile as sf; from scipy.signal import resample_poly
from pocketsphinx import Decoder
D,v,sp=sys.argv[1],sys.argv[2],float(sys.argv[3]); k=Kokoro(D+'/kokoro.onnx',D+'/voices.bin')
P=["Years of your life.","Every early start.","Every late finish.","Everything you learned.","Everything you fixed.","And it all has to fit, on one page.","Read by someone who has never met you.","So before they see it,","get an honest second opinion.","Doctor C V."]
O=[]
for i,p in enumerate(P):
    a,sr=k.create(p,voice=v,speed=sp,lang='en-gb' if v[0]=='b' else 'en-us')
    e=np.convolve(np.abs(a),np.ones(480)/480,'same'); w=np.where(e>.004)[0]; a=a[max(0,w[0]-480):w[-1]+1200]
    sf.write(f'{D}/{v}_{i}.wav',a,sr); y=(resample_poly(a,2,3)*32767*.9).clip(-32767,32767).astype(np.int16)
    txt=''.join(c for c in p.lower() if c.isalpha() or c==' ').replace('doctor c v','doctor c. v.')
    d=Decoder(samprate=16000,loglevel='FATAL'); al=[]
    try:
        d.set_align_text(txt); d.start_utt(); d.process_raw(y.tobytes(),full_utt=True); d.end_utt()
        al=[(s.word,round(s.start_frame/100,2),round((s.end_frame+1)/100,2)) for s in d.seg() if s.word[0] not in '<[(']
    except Exception as x: al=[str(x)]
    O.append(dict(t=p,d=round(len(a)/sr,3),w=al)); print(i,p,round(len(a)/sr,2),' '.join(f'{q[0]}@{q[1]}' if len(q)==3 else str(q) for q in al))
json.dump(O,open(f'{D}/{v}.json','w'))
