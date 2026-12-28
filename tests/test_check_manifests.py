import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from check_manifests import check_file, main  # noqa: E402

EXAMPLES = pathlib.Path(__file__).resolve().parent.parent / "examples"


def test_good_manifest_passes():
    assert check_file(EXAMPLES / "good.yaml") == []


def test_bad_manifest_reports_expected_issues():
    issues = check_file(EXAMPLES / "bad.yaml")
    joined = "\n".join(issues)
    assert "non-latest tag" in joined
    assert "resources.requests" in joined
    assert "resources.limits" in joined
    assert "readinessProbe" in joined
    assert "privileged" in joined
    assert "runAsNonRoot" in joined


def test_cli_exit_codes(capsys):
    assert main(["check_manifests.py", str(EXAMPLES / "good.yaml")]) == 0
    assert main(["check_manifests.py", str(EXAMPLES / "bad.yaml")]) == 1
    out = capsys.readouterr().out
    assert "FAIL:" in out


def test_non_workload_and_empty_yaml_ignored(tmp_path):
    cm = tmp_path / "config.yaml"
    cm.write_text("---\napiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: app-cfg\ndata:\n  k: v\n", encoding="utf-8")
    assert check_file(cm) == []

    empty = tmp_path / "empty.yaml"
    empty.write_text("---\n", encoding="utf-8")
    assert check_file(empty) == []


def test_missing_file_returns_nonzero():
    assert main(["check_manifests.py", "does-not-exist.yaml"]) == 2
