import sys
from PIL import Image
n,*i=sys.argv[1:]
for k in i:
  a=[Image.open(f'/root/w/shots/{n}-{k}-{m}.png').convert('RGB') for m in(0,1)];w,h=a[0].size;h=int(h*.86);o=Image.new('RGB',(w*2,h));[o.paste(b,(w*j,0)) for j,b in enumerate(a)];o.save(f'/root/w/shots/{n}p{k}.png')
