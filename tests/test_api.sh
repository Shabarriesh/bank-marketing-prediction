#!/usr/bin/env bash
# Simple API smoke tests using curl
# Usage: bash tests/test_api.sh [BASE_URL]

set -u

BASE_URL="${1:-http://127.0.0.1:5000}"
PASS=0
FAIL=0

check_case() {
    local name="$1"
    local expected_code="$2"
    local expected_pattern="$3"
    shift 3

    local resp_file
    resp_file=$(mktemp)
    local code
    code=$(curl -s -o "$resp_file" -w "%{http_code}" "$@")
    local body
    body=$(cat "$resp_file")
    rm -f "$resp_file"

    if [ "$code" = "$expected_code" ] && echo "$body" | grep -qE "$expected_pattern"; then
        echo "[PASS] $name (HTTP $code)"
        PASS=$((PASS + 1))
    else
        echo "[FAIL] $name (Expected HTTP $expected_code matching '$expected_pattern', got HTTP $code: $body)"
        FAIL=$((FAIL + 1))
    fi
}

echo "Running API tests against $BASE_URL ..."

check_case "GET / serves frontend" "200" "reset-btn" "$BASE_URL/"
check_case "GET /static/css/style.css" "200" "btn-reset" "$BASE_URL/static/css/style.css"
check_case "GET /static/js/script.js" "200" "/predict" "$BASE_URL/static/js/script.js"
check_case "GET /api returns info" "200" "Bank Marketing Campaign Prediction API" "$BASE_URL/api"
check_case "GET /health reports healthy" "200" '"model_loaded"[[:space:]]*:[[:space:]]*true' "$BASE_URL/health"

check_case "POST /predict valid input" "200" '"prediction"[[:space:]]*:[[:space:]]*"(yes|no)"' \
    -X POST "$BASE_URL/predict" -H "Content-Type: application/json" \
    -d '{"age":35,"job":"management","marital":"married","education":"tertiary","default":"no","balance":1500,"housing":"yes","loan":"no","contact":"cellular","day":15,"month":"may","campaign":2,"pdays":-1,"previous":0,"poutcome":"unknown"}'

check_case "POST /predict likely subscriber" "200" '"prediction"[[:space:]]*:[[:space:]]*"yes"' \
    -X POST "$BASE_URL/predict" -H "Content-Type: application/json" \
    -d '{"age":68,"job":"retired","marital":"married","education":"secondary","default":"no","balance":4500,"housing":"no","loan":"no","contact":"cellular","day":10,"month":"oct","campaign":1,"pdays":180,"previous":2,"poutcome":"success"}'

check_case "POST /predict missing fields" "400" '"Validation failed"' \
    -X POST "$BASE_URL/predict" -H "Content-Type: application/json" \
    -d '{"age":35,"job":"management"}'

check_case "POST /predict invalid age" "400" "must be at most 100" \
    -X POST "$BASE_URL/predict" -H "Content-Type: application/json" \
    -d '{"age":150,"job":"management","marital":"married","education":"tertiary","default":"no","balance":1500,"housing":"yes","loan":"no","contact":"cellular","day":15,"month":"may","campaign":2,"pdays":-1,"previous":0,"poutcome":"unknown"}'

check_case "POST /predict invalid job" "400" "Validation failed" \
    -X POST "$BASE_URL/predict" -H "Content-Type: application/json" \
    -d '{"age":35,"job":"astronaut","marital":"married","education":"tertiary","default":"no","balance":1500,"housing":"yes","loan":"no","contact":"cellular","day":15,"month":"may","campaign":2,"pdays":-1,"previous":0,"poutcome":"unknown"}'

check_case "POST /predict malformed JSON" "400" "malformed JSON" \
    -X POST "$BASE_URL/predict" -H "Content-Type: application/json" \
    -d '{bad json'

check_case "POST /predict non-JSON" "400" "Request must be JSON" \
    -X POST "$BASE_URL/predict" -H "Content-Type: text/plain" -d 'hello'

echo "----------------------------------------"
echo "Summary: $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
