# k8s-debug-kit

[![ci](https://github.com/qwertqaze102-prog/k8s-debug-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/qwertqaze102-prog/k8s-debug-kit/actions/workflows/ci.yml)

Two small tools I keep around for Kubernetes incidents and manifest reviews:

![k8s-debug-kit preview](assets/kdiag-preview.svg)

- **`kdiag.sh`** — grabs pods, events, services/endpoints/ingress, NetworkPolicies, `kubectl top`, node status, and (optionally) describe + current/previous container logs into one `.tar.gz` bundle.
- **`check_manifests.py`** — fast offline check for Deployment/StatefulSet/DaemonSet YAML before pushing: catches `:latest` or untagged images, missing requests/limits, missing `readinessProbe`, privileged containers, and missing `runAsNonRoot`.

## Usage

Collect a debug bundle during an incident:

```bash
chmod +x kdiag.sh
./kdiag.sh commerce payments-api-7f8d9c4b6-abc12
```

Check manifests locally or in CI:

```bash
pip install pyyaml
python check_manifests.py examples/good.yaml
python check_manifests.py examples/bad.yaml
```

## Tests

```bash
pip install pytest pyyaml
python -m pytest -q
```

## License

MIT
