#!/usr/bin/env bash
set -euo pipefail

# Collects quick diagnostic context for a namespace or single pod.
# Usage: ./kdiag.sh <namespace> [pod]

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <namespace> [pod]" >&2
  exit 2
fi

NS="$1"
POD="${2:-}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="debug-bundle-${NS}-${STAMP}"
mkdir -p "$OUT"

echo "Collecting diagnostics for namespace '$NS' into $OUT ..."

kubectl get pods -n "$NS" -o wide > "$OUT/pods.txt" 2>&1 || true
kubectl get events -n "$NS" --sort-by=.lastTimestamp > "$OUT/events.txt" 2>&1 || true
kubectl get svc,endpoints,ingress -n "$NS" -o wide > "$OUT/network.txt" 2>&1 || true
kubectl get networkpolicy -n "$NS" -o yaml > "$OUT/netpol.yaml" 2>&1 || true
kubectl top pods -n "$NS" > "$OUT/top-pods.txt" 2>&1 || true
kubectl get nodes -o wide > "$OUT/nodes.txt" 2>&1 || true

if [[ -n "$POD" ]]; then
  kubectl describe pod -n "$NS" "$POD" > "$OUT/pod-describe.txt" 2>&1 || true
  kubectl logs -n "$NS" "$POD" --all-containers --tail=200 > "$OUT/pod-logs.txt" 2>&1 || true
  kubectl logs -n "$NS" "$POD" --all-containers --previous --tail=200 > "$OUT/pod-logs-prev.txt" 2>&1 || true
fi

ARCHIVE="${OUT}.tar.gz"
tar -czf "$ARCHIVE" "$OUT"
rm -rf "$OUT"
echo "Done: $ARCHIVE"
