# malla.sh wN : remalla cada pieza con tres objetivos y se queda con la de menos dobleces
W=$1; shift
for l in "$@"; do set -- $l; echo "$1 $2 _1"; echo "$1 $(($2*93/100)) _2"; echo "$1 $(($2*107/100)) _3"; done | xargs -P4 -L1 timeout 280 python3 quad.py $W >/dev/null 2>&1
