#!/usr/bin/env sh
set -eu

BASE_URL="${BASE_URL:-http://localhost:3000}"
TEST_ID="qa-$(date +%s)"
URL="$BASE_URL/api/data/$TEST_ID"

echo "First request: expected X-Cache: MISS and roughly 500ms latency"
time curl -sS -D /tmp/autoscaling-caching-headers-1 -o /tmp/autoscaling-caching-body-1 "$URL"
grep -i '^X-Cache:' /tmp/autoscaling-caching-headers-1

echo "Second request: expected X-Cache: HIT and much lower latency"
time curl -sS -D /tmp/autoscaling-caching-headers-2 -o /tmp/autoscaling-caching-body-2 "$URL"
grep -i '^X-Cache:' /tmp/autoscaling-caching-headers-2

echo "Redis key and TTL"
docker compose exec -T redis redis-cli TTL "data:$TEST_ID"
