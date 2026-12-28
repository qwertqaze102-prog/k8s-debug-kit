# Kubernetes Triage Playbook

Quick reference pairing common pod failure states with `kdiag.sh` output and offline manifest checks.

| Symptom | What to inspect first | Tool / Check |
| :--- | :--- | :--- |
| `CrashLoopBackOff` | Previous container logs, exit code, env vars | `./kdiag.sh <ns> <pod>` (`logs --previous`) |
| `Pending` | Scheduler events, resource requests vs node capacity | Events section in `kdiag.sh` archive + `check_manifests.py` |
| `ImagePullBackOff` | Image tag, registry secret, `:latest` drift | `check_manifests.py` (`non-latest tag` rule) |
| `OOMKilled` (exit 137) | Memory limits vs actual working set | `resources.limits` check + container stats |
| Service unreachable | Endpoints list and `NetworkPolicy` selectors | Endpoints & policies captured by `kdiag.sh` |
