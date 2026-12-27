# pushtxt.sh n : met les textes de voix dans rawi-assets/tahqiqat/n/src/vo.json
cd /home/claude/ep/$1; mkdir -p src /home/claude/rawi-assets/tahqiqat/$1/src; python3 -c "
import json;exec(open('script.py').read())
o={g:'\n\n'.join(l for x in q for l in S[x]) for g,q in GROUPS.items()}
for g in o:open(f'src/{g}.txt','w').write(o[g])
json.dump(o,open('/home/claude/rawi-assets/tahqiqat/$1/src/vo.json','w'));print({g:len(t) for g,t in o.items()})"
cd /home/claude/rawi-assets; git add tahqiqat/$1; git commit -qm "voix $1"; git push -q origin HEAD 2>&1 | grep -v -i "warn\|LFS"; git rev-parse HEAD
