F=/projectnb/ds598ns/students/ysib/boundary/tmp/attn_dry.txt
wc -l $F; grep -c '^== ' $F; grep '^== ' $F | awk '{print $2}' | awk -F/ '{print $2}' | sed 's/[0-9]*$//' | sort | uniq -c
grep -v '^  \[' $F | grep -v '^== ' | grep . | head -20
echo ---; awk '/^== /{c++} c==1' $F | cut -c1-230
echo ---; grep -n 'prior_call' $F | head -3
n=$(grep -n 'prior_call' $F | head -1 | cut -d: -f1); [ -n "$n" ] && sed -n "$((n-14)),$((n+4))p" $F | cut -c1-260
