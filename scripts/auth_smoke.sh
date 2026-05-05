#!/usr/bin/env bash
set -euo pipefail

API_BASE_URL="${API_BASE_URL:-http://127.0.0.1:8000}"

echo "== Login =="
LOGIN_RESPONSE="$(curl -sS -X POST "$API_BASE_URL/auth/login" \
  -H 'Content-Type: application/json' \
  -d '{"username":"manager","password":"manager123"}')"
echo "$LOGIN_RESPONSE"

ACCESS_TOKEN="$(printf '%s' "$LOGIN_RESPONSE" | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')"
REFRESH_TOKEN="$(printf '%s' "$LOGIN_RESPONSE" | python3 -c 'import json,sys; print(json.load(sys.stdin)["refresh_token"])')"

echo "== Me =="
curl -sS "$API_BASE_URL/auth/me" -H "Authorization: Bearer $ACCESS_TOKEN"
echo

echo "== Refresh =="
REFRESH_RESPONSE="$(curl -sS -X POST "$API_BASE_URL/auth/refresh" \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$REFRESH_TOKEN\"}")"
echo "$REFRESH_RESPONSE"

NEW_REFRESH_TOKEN="$(printf '%s' "$REFRESH_RESPONSE" | python3 -c 'import json,sys; print(json.load(sys.stdin)["refresh_token"])')"

echo "== Logout =="
curl -sS -X POST "$API_BASE_URL/auth/logout" \
  -H 'Content-Type: application/json' \
  -d "{\"refresh_token\":\"$NEW_REFRESH_TOKEN\"}"
echo
