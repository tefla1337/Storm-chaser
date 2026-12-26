# addlocal.py <live local.json> <out> : Copper's jumps and cliffs on the map. Only the "copper" key changes
import json,sys
L=json.load(open(sys.argv[1]));J=lambda n,x,y,t,g=0,f=(0,650):dict(n=n,k='jump',x=x,y=y,t=t,f=list(f),**({'g':1} if g else {}))
L['copper']=[
J('Bush jump',1326.6,3794,"snow piled on one bush, about 30 ft to skier's right of the Sierra lift line and just below its fourth tower from the top. There's no rock or lip under it, only a slope of about 38°, so it takes a while to fill in. Top about 11,910 ft. Placed from a video, within about 12 ft"),
J('Upper bush hit',1276,3868,"a bushy lip on the edge of a small bench, just below the third tower from the top of Sierra. The ground under it drops about 20 to 25 ft over the next 33 ft. Bushes hold the snow, so it likely needs filling in too. No local name found; placed from a video, within about 15 ft"),
J('Onion Roll',1476,3957,"a round roll in the ground low in Union Peak Bowl, not a cliff. It goes from nearly flat to about 30° and grows into a big kicker as the season's snow builds up. Top about 11,900 ft. Placed from two videos"),
J('Contest rock',713,4482,"the big rock just below the West Ridge Traverse, a feature of the resort's 2023 freeride contest video. Drops about 20 to 30 ft within 20 ft on normal snow, onto a slope of about 35°. Lip about 12,270 ft. No local name found; matched from two drone angles, within about 15 ft"),
]
json.dump(L,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
