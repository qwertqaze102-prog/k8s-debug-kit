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
