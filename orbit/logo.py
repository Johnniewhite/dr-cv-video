"""python logo.py out_dir -- black wordmark on white, 10 px per unit"""
import re, sys, subprocess, os
o = sys.argv[1]; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../relaunch/logo.js')).read().split('window.SCOUT')[0]
p = re.findall(r'<path fill="currentColor"(?: fill-rule="evenodd")? d="(.*?)"', src)
open(o + '/logo.html', 'w').write('<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -80 395 86" width="3950" height="860"><rect x="0" y="-80" width="395" height="86" fill="#fff"/>' + ''.join(f'<path fill-rule="evenodd" d="{d}"/>' for d in p) + '</svg>')
subprocess.run(['node', '-e', "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3950,height:860}});await p.goto('file://'+process.argv[1]+'/logo.html');await p.screenshot({path:process.argv[1]+'/logo.png'});await b.close()})()", o], check=True)
