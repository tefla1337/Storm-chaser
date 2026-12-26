cd /home/user/hc
printf '%s\n' "jackson .2526 .569 62" "steamboat .94 .5 304" "winterpark .4 .5 20" "abasin .42 .30 330" "copper .5 .5 20" "altabird .5 .4 20" "snowmass .5 .5 30" "highlands .5 .45 20" | xargs -P3 -L1 sh -c 'SUN=1 E=.35 timeout 70 node zm.js t9 $0 $1 $2 $3 e_$0 110,900 2>&1 | grep -v 404'
