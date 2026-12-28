#!/usr/bin/env python3
"""Offline Kubernetes manifest baseline checker.

Checks Deployment/StatefulSet/DaemonSet specs for common production footguns:
- ':latest' or untagged container images
- missing CPU/memory requests or limits
- missing readinessProbe
- privileged securityContext
- missing runAsNonRoot
"""
from __future__ import annotations

import pathlib
import sys
from typing import Any

import yaml

WORKLOAD_KINDS = {"Deployment", "StatefulSet", "DaemonSet"}


def check_document(doc: dict[str, Any], source: str = "<input>") -> list[str]:
    if not isinstance(doc, dict):
        return []
    kind = doc.get("kind")
    if kind not in WORKLOAD_KINDS:
        return []

    name = doc.get("metadata", {}).get("name", "<unnamed>")
    pod_spec = doc.get("spec", {}).get("template", {}).get("spec", {}) or {}
    pod_sc = pod_spec.get("securityContext") or {}
    containers = pod_spec.get("containers") or []
    issues: list[str] = []

    for c in containers:
        cname = c.get("name", "<container>")
        ref = f"{source} {kind}/{name} [{cname}]"
        image = c.get("image", "")
        if not image or ":" not in image.split("/")[-1] or image.endswith(":latest"):
            issues.append(f"{ref}: image '{image}' must use an explicit non-latest tag")

        resources = c.get("resources") or {}
        if not resources.get("requests"):
            issues.append(f"{ref}: missing resources.requests")
        if not resources.get("limits"):
            issues.append(f"{ref}: missing resources.limits")

        if not c.get("readinessProbe"):
            issues.append(f"{ref}: missing readinessProbe")

        sc = c.get("securityContext") or {}
        if sc.get("privileged") is True:
            issues.append(f"{ref}: container runs privileged")

        if not (sc.get("runAsNonRoot") is True or pod_sc.get("runAsNonRoot") is True):
            issues.append(f"{ref}: runAsNonRoot is not enabled")

    return issues


def check_file(path: pathlib.Path) -> list[str]:
    docs = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
    findings: list[str] = []
    for doc in docs:
        findings.extend(check_document(doc, str(path)))
    return findings


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: check_manifests.py <file-or-dir> [...]", file=sys.stderr)
        return 2

    files: list[pathlib.Path] = []
    for arg in argv[1:]:
        p = pathlib.Path(arg)
        if p.is_dir():
            files.extend(sorted(p.rglob("*.y*ml")))
        elif p.is_file():
            files.append(p)
        else:
            print(f"Path not found: {p}", file=sys.stderr)
            return 2

    findings: list[str] = []
    for f in files:
        findings.extend(check_file(f))

    if findings:
        for line in findings:
            print(f"FAIL: {line}")
        return 1

    print(f"OK: checked {len(files)} file(s), no baseline issues found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
