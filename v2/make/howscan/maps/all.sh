export NODE_PATH=$(npm root -g); mkdir -p shots
one(){ timeout 170 node shoot.js $1 shots/$1.png 1680 1080 $2; }; export -f one
printf '%s\n' "eed6e40d 30" "f2c6728b 30" "a4031150 45" "75220fa6 45" "a7545ab9 60" "9709160f 80" "d20c6b03 90" "c97af835 90" "f2172add 90" "6b944386 90" | xargs -P 2 -L 1 bash -c 'one $0 $1'
echo done
