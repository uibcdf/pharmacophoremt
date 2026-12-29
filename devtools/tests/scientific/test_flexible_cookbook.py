"""Replay both flexible-receptor notebooks from the checkout without network or kernel."""

import contextlib
import io
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

from pharmacophoremt import pyunitwizard as puw

_ROOT = Path(__file__).resolve().parents[3]
_BOOK = _ROOT / "docs/content/cookbook"
_FIXTURES = _ROOT / "tests/data/flexible_receptor"


def _exercise(name):
    path = _BOOK / f"lysozyme_{name}.ipynb"
    cells = json.loads(path.read_text())["cells"]
    scope = {}
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        assert cell["execution_count"] is not None
        assert not any(item["output_type"] == "error" for item in cell["outputs"])
        expected = "".join(
            "".join(item["text"])
            for item in cell["outputs"]
            if item.get("name") == "stdout"
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(
                compile("".join(cell["source"]), f"{path}:{cell['id']}", "exec"), scope
            )
        assert output.getvalue() == expected, cell["id"]
    return scope


def test_mapped_inputs_and_transform_identity():
    digests = {
        "poses.json": "3272c7d2944017474b30c6edbf710930ed17685032c862bfff5ad5e9bea4ea32",
        "protein.csv": "407fcffe88823222e17102475797403f929c276fef40b1fcd866fcde21a925b9",
        "transforms.json": "e0a8a03ebcaa4facf96bc40b80ed19148c41b03b27fa232ddb21ec8d664d3f0b",
    }
    for name, digest in digests.items():
        assert sha256((_FIXTURES / name).read_bytes()).hexdigest() == digest
    transforms = json.loads((_FIXTURES / "transforms.json").read_text())
    assert set(transforms) == {"4W52", "4W59"}
    for t in transforms.values():
        rotation = np.array(t["rotation"])
        assert t["length_unit"] == "nm" and np.linalg.det(rotation) > 0
        np.testing.assert_allclose(rotation @ rotation.T, np.eye(3), rtol=0, atol=1e-12)


@pytest.mark.parametrize("unit", ["nm", "angstrom"])
def test_crystal_poses_at_both_scales_in_both_coordinate_systems(monkeypatch, unit):
    monkeypatch.chdir(_BOOK)
    with puw.context(
        standard_units=[unit, "ps", "radians", "K", "kJ/mol", "kJ/mol/nm", "1/ps"]
    ):
        ns = _exercise("crystal_contrast")
    data, proteins, results = ns["data"], ns["protein"], ns["reports"]
    assert len(results) == 6
    for (name, member), report in results.items():
        atom_names = data["poses"][name]["atoms"]
        xyz = np.array(data["poses"][name]["coordinates_nm"])
        # Both carbon-only SMILES place the six aromatic atoms last.
        ring = xyz[-6:]
        center = ring.mean(axis=0)
        normal = np.linalg.svd(ring - center, full_matrices=False)[2][-1]
        assert np.linalg.norm(center - data["disk"]["center"]) < 0.4 - 1e-12
        assert abs(normal @ data["disk"]["normal"]) > np.cos(np.pi / 6) + 1e-12
        (assigned,) = report["assignments"]
        assert assigned["site_index"] == 0 and assigned["feature"] == "aromatic ring"
        assert set(assigned["atom_indices"]) == set(range(len(xyz) - 6, len(xyz)))
        rejected = name == "3GZ" and member != "4W59-A"
        assert report["status"] == ("not_matched" if rejected else "matched")
        expected = {("CAA", "VAL111-CG2"), ("CAG", "VAL111-CB")} if rejected else set()
        observed = {
            (atom_names[c["atom_index"]], data["site"][c["site_index"] - 1])
            for c in report["excluded_volume_clashes"]
        }
        assert observed == expected
        keys, points = zip(*proteins[member].items(), strict=True)
        d = np.linalg.norm(xyz[:, None] - np.array(points), axis=2)
        assert {(atom_names[i], keys[j]) for i, j in np.argwhere(d < 0.12)} == expected


def test_elastic_path_keeps_center_and_sphere_decisions_separate(monkeypatch):
    monkeypatch.chdir(_ROOT)
    monkeypatch.setenv("MPLBACKEND", "Agg")
    ns = _exercise("elastic_probes")
    for table, count in [("original", 10), ("paths", 24)]:
        for kind in ("fixed", "moving"):
            supported = [r for r in ns[table] if ns["assess"](r, kind)[1]]
            assert len(supported) == count
            assert {r["probe"] for r in supported} == {"LEU84", "VAL87"}
    near = ns["profile"]("ALA99", 5)[0]
    assert near["member"] == "mode-5-0"
    assert ns["sphere"](near) == "intersects"
    assert ns["assess"](near, "moving") == (True, False)
    with pytest.raises(ValueError, match="unrounded"):
        ns["compare"](0.1200000005, 0.12)
