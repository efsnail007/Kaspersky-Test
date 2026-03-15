#!/usr/bin/env bash
set -euo pipefail

POST_URL="${1:-http://localhost:8000/public/report/export}"
LARGE_FILE="${2:-test_data/report_500mb.txt}"
SMALL_FILE="${3:-test_data/my.txt}"
UPLOAD_CONCURRENCY="${4:-15}"
BASELINE_REQUESTS="${5:-30}"
LOAD_REQUESTS="${6:-30}"
LOAD_INTERVAL="${7:-0.2}"
TMP_DIR="${TMPDIR:-/tmp}/kaspersky_compare_latency_$$"

mkdir -p "$TMP_DIR"

echo "post_url=$POST_URL"
echo "large_file=$LARGE_FILE"
echo "small_file=$SMALL_FILE"
echo "upload_concurrency=$UPLOAD_CONCURRENCY"
echo "baseline_requests=$BASELINE_REQUESTS"
echo "load_requests=$LOAD_REQUESTS"
echo "load_interval=${LOAD_INTERVAL}s"
echo

measure_post_series() {
  local count="$1"
  local interval="$2"
  local output_file="$3"
  local i

  : > "$output_file"
  for i in $(seq 1 "$count"); do
    curl -sS \
      -o /dev/null \
      -w "%{time_total}\n" \
      -F "file=@$SMALL_FILE" \
      "$POST_URL" >> "$output_file"
    sleep "$interval"
  done
}

summarize_series() {
  local label="$1"
  local input_file="$2"

  awk -v label="$label" '
    BEGIN {
      min = -1
      max = 0
      sum = 0
      count = 0
    }
    {
      value = $1 + 0
      if (min < 0 || value < min) min = value
      if (value > max) max = value
      sum += value
      count += 1
    }
    END {
      avg = count ? sum / count : 0
      printf "%s count=%d avg=%.6fs min=%.6fs max=%.6fs\n", label, count, avg, min, max
    }
  ' "$input_file"
}

run_upload() {
  local n="$1"
  curl -sS \
    -o "$TMP_DIR/upload_response_$n.json" \
    -w "upload user=$n code=%{http_code} total=%{time_total}s size_upload=%{size_upload} speed_upload=%{speed_upload}B/s\n" \
    -F "file=@$LARGE_FILE" \
    "$POST_URL" > "$TMP_DIR/upload_result_$n.txt"
}

export POST_URL LARGE_FILE SMALL_FILE TMP_DIR
export -f run_upload

echo "baseline measurement..."
measure_post_series "$BASELINE_REQUESTS" "$LOAD_INTERVAL" "$TMP_DIR/baseline_times.txt"
summarize_series "baseline" "$TMP_DIR/baseline_times.txt"
echo

echo "measurement under upload load..."
measure_post_series "$LOAD_REQUESTS" "$LOAD_INTERVAL" "$TMP_DIR/load_times.txt" &
MEASURE_PID=$!

seq 1 "$UPLOAD_CONCURRENCY" | xargs -I{} -P "$UPLOAD_CONCURRENCY" bash -lc 'run_upload "$@"' _ {}

wait "$MEASURE_PID"
summarize_series "under_load" "$TMP_DIR/load_times.txt"
echo

echo "upload results:"
cat "$TMP_DIR"/upload_result_*.txt
echo

echo "raw files: $TMP_DIR"
