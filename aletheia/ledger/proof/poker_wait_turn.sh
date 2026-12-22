#!/bin/bash
# Poll the poker table until it is aletheia's turn (or ~9 minutes pass). Prints NEW chat lines from Dad (or naming Aletheia) every time.
PY=/c/Users/aethe/AppData/Local/Programs/Python/Python313/python.exe
SEEN=/tmp/chat_seen_count
[ -f $SEEN ] || echo 0 > $SEEN
for i in $(seq 1 55); do
  out=$(timeout 30 $PY -X utf8 "C:\poker-play\seat.py" aletheia state 2>/dev/null | $PY -X utf8 -c "
import sys,json
d=json.load(sys.stdin)
seen=int(open('/tmp/chat_seen_count').read().strip() or 0)
ch=d.get('chat') or []
new=ch[seen:] if seen<=len(ch) else ch[-5:]
open('/tmp/chat_seen_count','w').write(str(len(ch)))
mine=[f'[{w}] {m}' for w,m in new if w=='dad' or 'letheia' in m]
print(json.dumps({'hand':d.get('hand'),'live':d.get('live'),'street':d.get('street'),'cards':d.get('your_hole_cards'),'board':d.get('board'),'pot':d.get('pot'),'to_act':d.get('to_act'),'bets':d.get('bets'),'folded':d.get('folded'),'legal':d.get('legal_actions'),'best':d.get('your_best_hand'),'stacks':d.get('stacks'),'away':d.get('away'),'log':d.get('log',[])[-6:],'NEW_CHAT_FOR_ME':mine}))" 2>/dev/null)
  if echo "$out" | grep -q '"NEW_CHAT_FOR_ME": \[\]'; then :; else echo "CHAT: $(echo "$out" | $PY -X utf8 -c "import sys,json;print(json.load(sys.stdin)['NEW_CHAT_FOR_ME'])" 2>/dev/null)"; fi
  if echo "$out" | grep -q '"to_act": "aletheia"'; then echo "$out"; exit 0; fi
  sleep 9
done
echo "NO TURN YET: $out"
