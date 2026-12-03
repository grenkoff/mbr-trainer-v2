#!/usr/bin/env bash

set -o errexit
set -o nounset
set -o pipefail

core="${CORE_URL:-http://localhost:8000}"
hand="BR9$RANDOM$RANDOM"
jar="$(mktemp)"
history="$(mktemp --suffix=.txt)"
trap 'rm -f "$jar" "$history"' EXIT

cat > "$history" <<HAND
Poker Hand #$hand: Tournament #9$RANDOM, Mystery Battle Royale \$25 Hold'em No Limit - Level11(700/1,400(175)) - 2026/10/18 20:21:40
Table '7' 9-max Seat #3 is the button
Seat 3: Hero (31,000 in chips)
Seat 5: e5f6a7b8 (5,000 in chips)
Hero: posts the ante 175
e5f6a7b8: posts the ante 175
Hero: posts small blind 700
e5f6a7b8: posts big blind 1,400
*** HOLE CARDS ***
Dealt to Hero [7c 2d]
Hero: folds
Uncalled bet (700) returned to e5f6a7b8
e5f6a7b8 collected 2,050 from pot
*** SUMMARY ***
HAND

stylesheet="$(curl -fsS "$core/static/site/site.css")"
if [[ "$stylesheet" != *tailwindcss* ]]; then
  echo "FAIL: the stylesheet was not built by the Tailwind CLI"
  exit 1
fi
curl -fsS -c "$jar" -o /dev/null "$core/upload/"
token="$(awk '$6 == "csrftoken" { print $7 }' "$jar")"
report="$(curl -fsS -b "$jar" -H "Referer: $core/upload/" \
  -F "csrfmiddlewaretoken=$token" -F "files=@$history;filename=e2e.txt" \
  "$core/upload/")"
if [[ "$report" != *"e2e.txt: раздач 1, сводок 0, сетапов 1"* ]]; then
  echo "FAIL: the upload page did not keep the hand history"
  exit 1
fi
echo "OK: the hand history went through the upload page into histories"

delivered=""
for _ in $(seq 1 20); do
  pending="$(docker compose exec -T core python manage.py shell --no-imports -c \
    'from server.common.outbox.models import Event; print(Event.objects.count())')"
  if [[ "$pending" == 0 ]]; then
    delivered="yes"
    break
  fi
  sleep 1
done
if [[ -z "$delivered" ]]; then
  echo "FAIL: core-relay did not deliver the facts of the upload"
  docker compose logs core-relay | tail -20
  exit 1
fi
echo "OK: the facts of the upload went through the outbox and core-relay"

for _ in $(seq 1 60); do
  solved="$(docker compose exec -T core python manage.py shell --no-imports -c \
    "from server.apps.library.models import Solution; print(Solution.objects.filter(setup__hand='$hand').count())")"
  if [[ "$solved" == 2 ]]; then
    echo "OK: core-solver solved the set-up of the upload with and without overcalls"
    exit 0
  fi
  sleep 1
done

echo "FAIL: core-solver did not solve the set-up of the upload in both variants"
docker compose logs core-solver | tail -20
exit 1
