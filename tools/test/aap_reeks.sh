#!/bin/bash
# Draait meerdere aaptesten parallel (4 tegelijk). Elke regel in $1: omgevingsvariabelen voor aap.py
mkdir -p aap/logs
poort=8800
while read -r regel; do
  [ -z "$regel" ] && continue
  poort=$((poort+1))
  ( env POORT=$poort $regel timeout 600 python3 aap.py 2>&1 | grep -v "agent-proxy\|accounts.google\|allowed\|Allowed\|README\|If a host" > aap/logs/$poort.log ) &
  while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 2; done
done < "$1"
wait
cat aap/logs/*.log
