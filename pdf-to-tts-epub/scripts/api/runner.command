#!/bin/bash
# Sends the prepared pages of the Pentagon Papers to the Claude API with your key, and fetches the answers.
# It talks to api.anthropic.com and nobody else, and sends only what lies in the folder "to send".
# LIMIT is in dollars: nothing more goes out once what was spent, plus what is on its way, would pass it.
# A request file is taken away once Claude has it; the scans and books are never touched.
# Close the window to stop. Start it again and it goes on where it was.
LIMIT=190
cd "$(dirname "$0")" || exit 1
mkdir -p "to send" answers state
API="https://api.anthropic.com/v1/messages/batches"
KEYFILE="../API key.txt"
key() { grep -o 'sk-ant-[A-Za-z0-9_-]*' "$KEYFILE" 2>/dev/null | head -1; }
if [ -z "$(key)" ]; then echo "There is no key in \"API key.txt\"."; read -r -p "Press Return to close. " _; exit 1; fi
if [ -z "$AWAKE" ] && command -v caffeinate >/dev/null; then export AWAKE=1; exec caffeinate -i /bin/bash "$PWD/$(basename "$0")"; fi          # the Mac stays awake while this runs
say() { printf '%s  %s\n' "$(date '+%H:%M:%S')" "$1" | tee -a state/log.txt; }
ask() { printf 'header = "x-api-key: %s"\nheader = "anthropic-version: 2023-06-01"\n' "$(key)" | curl -sS -K - "$@"; }           # the key is not shown and not written anywhere
sum() { cat state/*."$1" 2>/dev/null | awk '{s+=$1} END {printf "%.2f", s+0}'; }                      # dollars: spent or pending
dollars() {                                                                                           # what one file of answers cost, half price of a batch
  tr ',{}' '\n\n\n' < "$1" | awk -F: '/^"input_tokens":/{i+=$2} /^"output_tokens":/{o+=$2} /^"cache_read_input_tokens":/{r+=$2} /^"ephemeral_5m_input_tokens":/{w+=$2} /^"ephemeral_1h_input_tokens":/{h+=$2} END {printf "%.4f\n",(i*2+o*10+r*0.2+w*2.5+h*4)/1000000}'
}
echo; echo "Pentagon Papers: pages to the Claude API. Leave this window open; close it to stop."; echo "Limit: \$$LIMIT. Nothing to do here."; echo
last=""
while true; do
  for f in "to send"/*.json; do
    [ -e "$f" ] || continue
    n=$(basename "$f" .json); [ -e "state/$n.id" ] || [ -e "state/$n.failed" ] && continue
    c=$(cat "to send/$n.cost" 2>/dev/null || echo 999)
    if [ "$(echo "$(sum spent) $(sum pending) $c $LIMIT" | awk '{print ($1+$2+$3>$4)?1:0}')" = 1 ]; then [ -e "state/$n.waits" ] || say "$n waits: about \$$c more would pass the limit"; touch "state/$n.waits"; continue; fi
    say "sending $n ($(du -m "$f" | cut -f1) MB) ..."
    code=$(ask -X POST -H "content-type: application/json" --data-binary @"$f" -o "state/$n.answer" -w '%{http_code}' --max-time 1800 "$API")
    id=$(grep -o '"id": *"msgbatch_[A-Za-z0-9_]*"' "state/$n.answer" 2>/dev/null | head -1 | grep -o 'msgbatch_[A-Za-z0-9_]*')
    if [ "$code" = 200 ] && [ -n "$id" ]; then echo "$id" > "state/$n.id"; echo "$c" > "state/$n.pending"; rm -f "state/$n.waits" "$f"; say "$n is with Claude"
    elif [ "$code" = 429 ] || [ "$code" = 000 ] || [ "${code:0:1}" = 5 ]; then say "$n: no luck ($code), trying again in a minute"; sleep 60
    else cp "state/$n.answer" "state/$n.failed"; say "$n was refused ($code): $(head -c 300 "state/$n.answer")"; fi
  done
  open=0; line=""
  for g in state/*.id; do
    [ -e "$g" ] || continue
    n=$(basename "$g" .id); [ -e "answers/$n.jsonl" ] && continue
    open=$((open+1)); ask -o "state/$n.now" --max-time 60 "$API/$(cat "$g")"
    if grep -q '"processing_status": *"ended"' "state/$n.now" 2>/dev/null; then
      if ask --fail -o "answers/$n.part" --max-time 1800 "$API/$(cat "$g")/results"; then
        mv "answers/$n.part" "answers/$n.jsonl"; dollars "answers/$n.jsonl" > "state/$n.spent"; rm -f "state/$n.pending"
        say "$n is back: $(wc -l < "answers/$n.jsonl" | tr -d ' ') pages, \$$(cut -c1-5 "state/$n.spent"). Spent so far: \$$(sum spent)"
      fi
    else line="$line $n: $(grep -o '"succeeded": *[0-9]*' "state/$n.now" 2>/dev/null | grep -o '[0-9]*$' || echo '?') done;"; fi
  done
  date '+%s' > state/alive
  if [ -e "to send/finished" ] && [ $open = 0 ]; then say "Everything is back. Spent: \$$(sum spent). You can close this window."; exit 0; fi
  if [ "$line" != "$last" ] && [ -n "$line" ]; then say "working:$line"; last="$line"; fi
  sleep 20
done
