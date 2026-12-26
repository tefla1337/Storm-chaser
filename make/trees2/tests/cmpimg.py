from PIL import Image,ImageDraw,ImageFont
P='/home/user/tr/ph/'
F=ImageFont.load_default(26)
rows=[('Steamboat, near the summit',P+'steamboat/10.jpg',(0,250,1000,1000),'os1-90','ns1-90'),('Winter Park',P+'winterpark/16.jpg',None,'owp-60','mwp-60'),('A-Basin, lower mountain',P+'summit/40.jpg',None,'oab-80','mab-80')]
W,H=620,560;o=Image.new('RGB',(W*3+40,(H+44)*3+44),'white');d=ImageDraw.Draw(o)
def fit(i,w,h,cy=.5):
    s=max(w/i.width,h/i.height);i=i.resize((int(i.width*s+.5),int(i.height*s+.5)),Image.LANCZOS);x=(i.width-w)//2;y=int((i.height-h)*cy);return i.crop((x,y,x+w,y+h))
for k,t in enumerate(('Real photo','Live map now','New trees')):d.text((k*(W+20)+6,8),t,fill='black',font=F)
for r,(n,p,c,a,b) in enumerate(rows):
    y=44+r*(H+44);i=Image.open(p).convert('RGB')
    if c:i=i.crop((0,int(i.height*.15),int(i.width*.62),int(i.height*.72)))
    for k,j in enumerate((i,Image.open(f'out/zm-{a}.png').convert('RGB'),Image.open(f'out/zm-{b}.png').convert('RGB'))):o.paste(fit(j,W,H,.5 if k==0 else .75 if r<2 else .9),(k*(W+20),y))
    d.text((6,y+H+6),n,fill='black',font=F)
o.save('out/trees-compare.jpg',quality=88);print(o.size)
