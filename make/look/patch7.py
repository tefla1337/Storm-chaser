# the page's sentence about snow in the gullies: measured on six mountains, by eye at Alta/Snowbird and Jackson. patch7.py <page in> <page out>
import sys
s=open(sys.argv[1]).read()
def r(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
r("(the middle depth since 2000 at nearby SNOTEL stations), which fills small gullies.","(the middle depth since 2000 at nearby SNOTEL stations). <span id=\"fineG\"></span>")
r("close(1);$('fineN').hidden=false;","close(1);$('fineG').textContent=M.m=='altabird'||M.m=='jackson'?'How much it fills a gully was set by eye.':'How much it fills a gully was fitted to snow depths NASA measured in April 2019 at Highlands and Copper, and checked at A-Basin. Those can’t show gullies narrower than about 20 feet. Ruts and bumps under about 10 feet wide are smoothed over by eye.';$('fineN').hidden=false;")
open(sys.argv[2],'w').write(s)
