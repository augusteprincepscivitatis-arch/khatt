# Assembles the web part of the Android app from the PWA files in the repo root.
import os, re, shutil, sys
root=sys.argv[1] if len(sys.argv)>1 else '..'
smoke='--smoke' in sys.argv
www='www'; shutil.rmtree(www,ignore_errors=True); os.makedirs(www)
for f in ('index.html','manifest.webmanifest'): shutil.copy(os.path.join(root,f),www)
for d in ('fonts','icons'): shutil.copytree(os.path.join(root,d),os.path.join(www,d))
shutil.copy('node_modules/@capacitor/core/dist/capacitor.js',www)
p=os.path.join(www,'index.html'); s=open(p,encoding='utf-8').read()
s=s.replace('<link rel="manifest" href="manifest.webmanifest">','')
assert '<head>' in s
s=s.replace('<head>','<head>\n<script src="capacitor.js"></script>',1)
if smoke:
    shutil.copy('smoke.js',www); s=s.replace('</body>','<script src="smoke.js"></script>\n</body>',1)
open(p,'w',encoding='utf-8').write(s)
print('www ready', sum(len(fs) for _,_,fs in os.walk(www)), 'files')
