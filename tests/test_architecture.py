"""Architectural tests enforcing dependency direction and test strategy.

Dependency rule (Hexagonal Architecture):
  core   → nothing (no outward imports)
  infrastructure → core only
  presentation   → core only

Test strategy per layer:
  tests/core/           → @pytest.mark.unit
  tests/infrastructure/ → @pytest.mark.integration
  tests/presentation/   → @pytest.mark.e2e
"""

import ast
import textwrap
from pathlib import Path

import pytest

_SRC = Path(__file__).parent.parent / "src" / "task_tracker_tui"
_TESTS = Path(__file__).parent

_PACKAGE = "task_tracker_tui"

_FORBIDDEN_IMPORTS: dict[str, list[str]] = {
    "core": [
        f"{_PACKAGE}.infrastructure",
        f"{_PACKAGE}.presentation",
    ],
    "infrastructure": [
        f"{_PACKAGE}.presentation",
    ],
}


def _collect_imports(path: Path) -> list[str]:
    """Return all module names imported in a Python source file."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.append(node.module)
    return names


def _source_files(layer: str) -> list[Path]:
    return list((_SRC / layer).rglob("*.py"))


class TestLayerDependencyDirection:
    """Core must not import infrastructure or presentation.
    Infrastructure must not import presentation."""

    @pytest.mark.parametrize("source_file", _source_files("core"))
    def test_core_has_no_outward_imports(self, source_file: Path) -> None:
        forbidden = _FORBIDDEN_IMPORTS["core"]
        imports = _collect_imports(source_file)
        violations = [i for i in imports if any(i.startswith(f) for f in forbidden)]
        assert not violations, (
            f"{source_file.relative_to(_SRC)} imports outer-layer module(s): {violations}"
        )

    @pytest.mark.parametrize("source_file", _source_files("infrastructure"))
    def test_infrastructure_does_not_import_presentation(self, source_file: Path) -> None:
        forbidden = _FORBIDDEN_IMPORTS["infrastructure"]
        imports = _collect_imports(source_file)
        violations = [i for i in imports if any(i.startswith(f) for f in forbidden)]
        assert not violations, (
            f"{source_file.relative_to(_SRC)} imports presentation module(s): {violations}"
        )


class TestTestStrategyMarkers:
    """Every layer's test directory must carry the correct pytest marker
    via its conftest.py so that tests can be filtered by strategy."""

    def _read_conftest_markers(self, layer_tests_dir: Path) -> list[str]:
        conftest = layer_tests_dir / "conftest.py"
        assert conftest.exists(), f"Missing conftest.py in {layer_tests_dir}"
        source = conftest.read_text(encoding="utf-8")
        tree = ast.parse(source)
        markers: list[str] = []
        for node in ast.walk(tree):
            # Match:  pytestmark = pytest.mark.<name>
            if (
                isinstance(node, ast.Assign)
                and any(
                    isinstance(t, ast.Name) and t.id == "pytestmark"
                    for t in node.targets
                )
            ):
                value = node.value
                # Support both single mark and list of marks
                candidates = value.elts if isinstance(value, ast.List) else [value]
                for candidate in candidates:
                    if (
                        isinstance(candidate, ast.Attribute)
                        and isinstance(candidate.value, ast.Attribute)
                        and isinstance(candidate.value.value, ast.Name)
                        and candidate.value.value.id == "pytest"
                        and candidate.value.attr == "mark"
                    ):
                        markers.append(candidate.attr)
        return markers

    def test_core_tests_use_unit_marker(self) -> None:
        markers = self._read_conftest_markers(_TESTS / "core")
        assert "unit" in markers, (
            "tests/core/conftest.py must declare pytestmark = pytest.mark.unit"
        )

    def test_infrastructure_tests_use_integration_marker(self) -> None:
        markers = self._read_conftest_markers(_TESTS / "infrastructure")
        assert "integration" in markers, (
            "tests/infrastructure/conftest.py must declare pytestmark = pytest.mark.integration"
        )

    def test_presentation_tests_use_e2e_marker(self) -> None:
        markers = self._read_conftest_markers(_TESTS / "presentation")
        assert "e2e" in markers, (
            "tests/presentation/conftest.py must declare pytestmark = pytest.mark.e2e"
        )
