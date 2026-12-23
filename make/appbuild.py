# Builds the web app's copy of the page (maps/): no outside files, an "Experimental" line, a link back to the app.
import re,shutil,os,subprocess,sys
O=sys.argv[1];os.makedirs(O,exist_ok=True)
for f in os.listdir(O):
    if os.path.isfile(O+'/'+f):os.remove(O+'/'+f)
for f in os.listdir('site'):
    if f!='index.html':shutil.copy('site/'+f,O)
g=lambda u:subprocess.run(['curl','-sL','-m','30','-A','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36',u],capture_output=True,check=True).stdout
s=open('site/index.html').read()
js=g('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js');assert len(js)>500000;open(O+'/three.min.js','wb').write(js)
u=re.search(r'<link href="(https://fonts.googleapis.com/[^"]*)"[^>]*>',s);css=g(u[1].replace('&amp;','&')).decode();F=''
for b in re.findall(r'/\* latin \*/\s*(@font-face \{.*?\})',css,re.S):
    w=re.search(r'font-weight: (\d+)',b)[1];x=re.search(r'url\((\S+?)\)',b)[1];open(f'{O}/barlow-{w}.woff2','wb').write(g(x));F+=re.sub(r'\s+',' ',b.replace(x,f'barlow-{w}.woff2'))
assert F.count('woff2')>=4
def r(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
r(u[0],'<style>'+F+'</style>');r('https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js','three.min.js')
r('<header class="band"><div class="in">','<header class="band"><div class="in"><p id="exp"><a href="../">Back to the forecast</a><b>Experimental, not tested yet.</b> A guide to compare with what you find, not a forecast to rely on.</p>')
r('footer{border-top','#exp{display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center;max-width:none;margin:-8px 0 14px;padding:8px 12px;border-radius:6px;background:#ffd400;color:#13211d}#exp a{color:#13211d;font-weight:600;min-height:28px;display:inline-flex;align-items:center}\nfooter{border-top')
s=re.sub(r'<meta name="claude:search"[^>]*>\n?','',s);r('</title>','</title><meta name="robots" content="noindex">')
r('<script src="three.min.js"></script>','<script>window.LIVE=1</script><script src="three.min.js"></script>')
open(O+'/index.html','w').write(s)
bad=[x for x in re.findall(r'(?:src|href)="(https?://[^"]*)"',s)];print('outside links (all <a>):',bad);print(len(os.listdir(O)),'files',sum(os.path.getsize(O+'/'+f) for f in os.listdir(O))//10**6,'MB')
