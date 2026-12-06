#!/bin/bash
# usage: redo.sh name "new action sentence"  -> deletes clip+claim, rewrites prompt, pushes
cd /home/claude/ton-corps-si-videos
for i in 1 2 3 4 5 6; do
  git pull -q --rebase --autostash 2>/dev/null
  python3 - "$1" "$2" <<'P'
import json,sys
n,act=sys.argv[1],sys.argv[2]; d=json.load(open('prompts/hfk2.json')); v=d['videos'][n]
v['prompt']=act+v['prompt'][v['prompt'].find(' Animate this exact image'):]
json.dump(d,open('prompts/hfk2.json','w'),indent=1,ensure_ascii=False)
P
  git rm -q --ignore-unmatch videos/hfk2/$1.mp4 claims/hfk2_$1 logs/wan_hfk2_$1.txt; git add prompts/hfk2.json
  git commit -qm "Refait le plan raté $1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01KosBsd8iNZGLHdZZrWtYZZ" 2>/dev/null
  git -c push.negotiate=true push -q 2>/dev/null && echo "relancé $1" && break; sleep 5
done
rm -f /home/claude/tcs/seen_$1
