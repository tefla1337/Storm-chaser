#!/bin/bash
# A private preview of "How it works" alone: howpreview.sh PACK NEED OUT   (PACK: pack.py's folder; NEED: the files its pages ask for, one a line)
# The other pages aren't in it, so a link to one opens the live app in a new tab.
set -e
rm -rf "$3"; mkdir "$3"
while read -r f || [ -n "$f" ]; do mkdir -p "$3/$(dirname "$f")"; cp "$1/$f" "$3/$f"; done < "$2"
python3 - "$3/index.html" <<'P'
import re, sys
p = sys.argv[1]; s = open(p).read()
s = re.sub(r"<title>.*?</title>", "<title>Storm Chaser: how it works</title>", s, count=1)
s = re.sub(r'(<meta name="claude:search" content=")[^"]*', r"\1How the Storm Chaser ski forecast works: how a snow number is made, the models, the grading, the tests on past winters, the 3D maps, and flow charts of the machine behind it.", s, count=1)
s = s.replace("<head>", """<head>
<script>
if (!location.hash.startsWith("#how")) location.hash = "#how";
const out = () => document.querySelectorAll('a[href^="#"]:not([href^="#how"]), a[href="old.html"]').forEach((a) => ((a.href = "https://tefla1337.github.io/Storm-chaser/" + a.getAttribute("href")), (a.target = "_blank")));
new MutationObserver(out).observe(document, { childList: true, subtree: true });
</script>""", 1)
open(p, "w").write(s)
P
