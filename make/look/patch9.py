# the page's words once every mountain has the measured gullies and the short cliffs. patch9.py <page in> <page out>
import sys
s=open(sys.argv[1]).read()
def r(a,b):
    global s
    assert s.count(a)==1,a;s=s.replace(a,b)
r("M.m=='altabird'||M.m=='jackson'?'How much it fills a gully was set by eye.':","")
r("Bare rock is drawn on the snow view on cliffs steeper than about 50° that hold little snow.","Cliffs steeper than about 50° that drop about 10 feet or more are kept nearly clear of snow. On the snow view, most of those out in the open show bare rock. That part is by eye, checked against a few winter photos.")
r("It isn’t today’s snow cover.","None of this is today’s snow cover.")
open(sys.argv[2],'w').write(s)
