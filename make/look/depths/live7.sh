# the live maps folder with all eight mountains' depths, as it would be after the push. live7.sh : live/ (already c99cd26's files) + dd/
cd /root/w; rm -rf live7; mkdir live7; cp -al live/maps live7/maps; M=live7/maps; rm -f $M/t.html
put(){ mkdir -p $2; for f in $1/$3-t*_*-*.*; do case $f in *x.json|*-photo.webp) ;; *) cp $f $2/;; esac; done; cp $1/$3-tiles.json $1/$3-fine.json $2/; }
for m in copper winterpark abasin steamboat snowmass highlands jackson; do
rm $M/$m-t[0-9]*-h.png $M/$m-t[0-9]*-rock.webp $M/$m-t[0-9]*-lit-*.webp $M/$m-t[0-9]*-fine.webp $M/$m-tiles.json $M/$m-fine.json
put dd/$m-avg $M $m; for v in now rec; do n=$(python3 -c "import json;print(int(json.load(open('src/stations.json'))['$m']['$v']['inch']+.5))"); put dd/$m-$v $M/$m-d$n $m; done; done
rm $M/depths.json; python3 src/mkdepths.py $M/depths.json; ls live7/maps/ | grep -c .; find $M -type f | wc -l; du -sm $M
