from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATE = ROOT / "scripts" / "run_v2_ci_gate.py"

REQUIRED_COVERAGE = {
    "standard_project",
    "legacy_v1_fixture",
    "extended_legacy_fixture",
    "migration",
    "builder_knowledge",
    "eval_definitions",
    "generators",
    "gpt_distributions",
    "runtime_parity",
    "project_unpack_and_validate",
    "full_end_to_end_regression",
}


def test_v2_gate_declares_all_plan_step_30_coverage():
    text = GATE.read_text(encoding="utf-8")
    for name in REQUIRED_COVERAGE:
        assert f'"{name}"' in text
    assert "--full-pytest" in text
    assert "ea-stodjare-project-" in text
    assert '"scripts/package_release.py"' not in text
    assert "validate_distributions.py" in text
    assert "validate_runtime_parity.py" in text
    assert "run_full_e2e_regression.py" in text


def test_workflows_use_central_gate_and_release_is_blocking():
    ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    dist = (ROOT / ".github/workflows/build-distributions.yml").read_text(encoding="utf-8")
    artifacts = (ROOT / ".github/workflows/build-artifacts.yml").read_text(encoding="utf-8")
    assert "run_v2_ci_gate.py" in ci and "--full-pytest" in ci
    assert "run_v2_ci_gate.py" in release and "--mode release" in release and "--full-pytest" in release
    assert "package_release.py" not in release
    assert "dist/*.zip" in release
    assert "gh release create" in release and release.index("run_v2_ci_gate.py") < release.index("gh release create")
    assert "v2-release-gate.json" in release
    assert "run_v2_ci_gate.py" in dist
    assert "DELIVERY-MANIFEST.json" in dist
    assert "SHA256SUMS.txt" in dist
    assert "run_v2_ci_gate.py" in artifacts

def test_openai_plugin_is_a_first_class_distribution():
    builder=(ROOT/"scripts/build_distributions.py").read_text(encoding="utf-8")
    validator=(ROOT/"scripts/validate_distributions.py").read_text(encoding="utf-8")
    project=(ROOT/"gpt-project.yaml").read_text(encoding="utf-8")
    parity=(ROOT/"runtime-parity.yaml").read_text(encoding="utf-8")
    assert "plugin.json" in builder
    assert "plugin.json" in builder and "runtime-contract.json" in builder
    assert "plugin" in validator
    assert "custom_gpt:" in project and "claude_skills:" in project
    assert "openai_plugin:" in parity and "claude_skills:" in parity and "host_execution_verified: false" in parity


def test_release_uses_one_canonical_project_archive():
    gate = GATE.read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "ea-stodjare-project-" in gate
    assert "project_unpack_and_validate" in gate
    assert '"scripts/package_release.py"' not in gate
    assert "package_release.py" not in workflow
    assert "ea-stodjare-*.release.json" not in workflow
    assert "dist/*.zip" in workflow
    # Old packager remains available as a historical developer command,
    # but it must not be invoked by the automatic release paths.
    legacy = ROOT / "scripts/package_release.py"
    assert legacy.is_file()


def test_gate_help_is_runnable():
    proc = subprocess.run(["python3", str(GATE), "--help"], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.returncode == 0
    assert "--mode" in proc.stdout
    assert "--report-file" in proc.stdout


def test_release_report_is_separate_from_distribution_manifest():
    release = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "--report-file build/v2-release-gate.json" in release
    assert "dist/v2-release-gate.json" not in release
    assert release.count("build/v2-release-gate.json") == 3  # gate, artifact upload, release upload


def test_gate_rejects_mutable_report_inside_dist_before_running_steps(tmp_path):
    for path in ("dist/v2-release-gate.json", "build/../dist/nested/report.json",
                 str(tmp_path / "dist" / "absolute.json")):
        proc = subprocess.run(
            ["python3", str(GATE), "--project-root", str(tmp_path),
             "--mode", "release", "--version", "2.3.1", "--report-file", path],
            cwd=ROOT, text=True, capture_output=True,
        )
        assert proc.returncode == 2
        assert "utanför dist/" in proc.stderr
        assert not (tmp_path / "dist").exists()
