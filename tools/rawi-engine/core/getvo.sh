# getvo.sh n "1_42PM" "1_42PM (1)" ... : range les voix a b c… et aligne
n=$1; shift; cd /home/claude/ep/$n; mkdir -p src; i=0; L=(a b c d e f g h)
for t in "$@"; do cp "/mnt/user-data/uploads/Downloads/Generated Audio December 27, 2026 - $t.wav" src/${L[$i]}.wav; i=$((i+1)); done
python3 ../core/mkal.py
