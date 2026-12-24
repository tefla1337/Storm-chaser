#!/bin/bash
# WindNinja momentum solver: mom.sh <mountain> <direction> <mesh cells> <threads> <iterations>
. /tmp/w/of/env.sh; W=/tmp/w/wn/mm/envs/wn; D=/tmp/w/of/o/$1-$3/$2; mkdir -p $D; cp /tmp/w/wn/o/p-$1/dem.tif $D/dem.tif
export GDAL_DATA=$W/share/gdal PROJ_LIB=$W/share/proj WINDNINJA_DATA=$W/share/windninja
S=$(date +%s); $W/bin/WindNinja_cli --num_threads $4 --elevation_file $D/dem.tif --initialization_method domainAverageInitialization --input_speed 10 --input_speed_units mps --output_speed_units mps --input_direction $2 --input_wind_height 10 --units_input_wind_height m --output_wind_height 10 --units_output_wind_height m --vegetation grass --mesh_count $3 --momentum_flag true --number_of_iterations $5 --write_ascii_output true --ascii_out_resolution 40 --units_ascii_out_resolution m --output_path $D > $D/log 2>&1
echo $1 $2 $3 exit $? $(( $(date +%s)-S )) s; tail -3 $D/log; ls $D | head -20
