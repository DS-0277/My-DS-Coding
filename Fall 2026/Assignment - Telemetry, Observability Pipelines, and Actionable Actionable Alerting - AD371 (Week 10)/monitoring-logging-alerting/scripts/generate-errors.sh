#!/usr/bin/env sh
set -eu

for i in $(seq 1 40); do
  curl -s -o /dev/null http://localhost:3000/api/error
done

echo "Generated 40 requests against /api/error"
