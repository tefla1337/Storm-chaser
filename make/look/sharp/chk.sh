# syntax check of the page's scripts
python3 - "$1" <<'P'
import re,sys,subprocess
for k,x in enumerate(re.findall(r'<script[^>]*>(.*?)</script>',open(sys.argv[1]).read(),re.S)):
    open('/tmp/r.js','w').write(x);r=subprocess.run(['node','--check','/tmp/r.js'],capture_output=True,text=True)
    if r.returncode:print(k,r.stderr[:600])
P
