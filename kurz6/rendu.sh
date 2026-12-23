O=$1; N=$(python3 -c "from film6 import *;print(int(END*60))"); M=$((N/2)); python3 film6.py r 0 $M p0.mp4 & A=$!; python3 film6.py r $M $N p1.mp4 & D=$!; wait $A && wait $D && python3 son6.py || exit 1
printf "file p0.mp4\nfile p1.mp4\n" > l.txt; bash son.sh $O
