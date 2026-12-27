"""Offline guards for paired five-choice CDK2 transfer panels."""

import csv
from hashlib import sha256
from types import SimpleNamespace

import numpy as np
import pytest
from rdkit import Chem

from devtools import compare_cdk2_transfer as study
from pharmacophoremt import pyunitwizard as puw


def _screen(n=8):
    # The two common donors follow the other contacts in file order.
    # Pose 5 fails only the secondary veto and 6 and 7 have no contacts.
    a = [[1], [2], [3], [4], [1], [1], [], []]
    b = [[], [], [3], [4], [2], None, [], []]
    contacts = {k: v[:n] + [None] * (96 - n) for k, v in (("1HCK", a), ("1HCL", b))}
    orders = study.placement._all_orders(contacts)
    measurements = {}
    for k, d in (
        ("1HCK", [3.2, 3.5, 1.8, 1.8, 3.1, 3.4, 2.6, 3.7]),
        ("1HCL", [3.2, 2.7, 3.5, 3.5, 3.1, 0.9, 4.0, 3.6]),
    ):
        measurements[k] = {
            "minimum": study.cdk._record(np.array(d + [0.9] * 88), "minimum")
        }
    return {
        "contacts": contacts,
        "orders": orders,
        "choices": study.placement._choices(orders),
        "measurements": measurements,
    }


def test_transfer_panel_has_distinct_keys_and_complete_sources():
    panel = study._panel()
    with study._INTAKE.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    names = [line.split()[3] for line in study._SOURCES.read_text().splitlines()]
    assert len(rows) == 24 and len(panel) == 12
    assert set(panel).isdisjoint(study.cdk._PANEL)
    assert len({x["inchikey"] for x in rows if x["decision"] == "include"}) == 12
    assert len(names) == len(set(names)) == 53
    for r in rows:
        assert f"pdb/{r['pdb']}.cif" in names
        assert f"ccd/{r['component']}.cif" in names
    assert panel["LZM"] == ("2VTM", "A", 1299)
    assert [r["component"] for r in rows if r["decision"] == "repeat"] == ["CMG"]


def test_reserved_choice_preserves_priorities_ties_and_alternate_units():
    with puw.context(standard_units=["pm", "fs"]):
        result = study._choices(_screen())
        assert result == {
            "order": [2, 3, 0, 4, 1, 5, 7, 6],
            "available_contacts": 6,
            "shortfall": 0,
            "contact_first": [2, 3, 0, 4, 1],
            "reserved": [2, 3, 0, 4, 7],
        }
        errors = [2.000001] * 96
        errors[7] = 2.0
        evaluation = study._evaluate(result, errors)
        assert evaluation["changes"] == {
            "incoming": [7],
            "outgoing": [1],
            "gained": [7],
            "lost": [],
            "coverage_delta": 1,
        }
        assert study.prior._read_length(evaluation["reserved"]["best"], "rmsd") == 2.0
        errors[1] = 1.7
        evaluation = study._evaluate(result, errors)
        assert evaluation["changes"]["coverage_delta"] == 0
        assert evaluation["changes"]["lost"] == [1]
        errors[7] = 2.1
        assert study._evaluate(result, errors)["changes"]["coverage_delta"] == -1


def test_empty_short_and_contact_only_files_keep_all_available_places():
    for n in range(7):
        result = study._choices(_screen(n))
        assert result["reserved"] == result["contact_first"] == result["order"][:5]
        assert result["shortfall"] == max(0, 5 - n)
        values = study._evaluate(result, [1.0] * 96)
        assert values["reserved"]["count"] == min(n, 5)
        assert values["changes"]["coverage_delta"] == 0
        assert (values["reserved"]["best"] is None) == (n == 0)


def test_donorless_control_keeps_veto_distinct_from_empty_contacts(monkeypatch):
    cdk = study.cdk
    xyz = np.zeros((96, 1, 3))
    monkeypatch.setattr(cdk.msm, "get", lambda *args, **kwargs: cdk._angstrom(xyz))
    monkeypatch.setattr(cdk.msm, "select", lambda *args, **kwargs: [0])
    monkeypatch.setattr(cdk, "get_features", lambda *args, **kwargs: {"features": []})
    monkeypatch.setattr(
        cdk, "_distances", lambda points, protein: np.full((96, 1, 1), 2.0)
    )
    evaluator = SimpleNamespace(
        evaluate=lambda system, structure_index, pose_id: {
            "status": "matched" if structure_index else "not_matched"
        }
    )
    receptors = {key: (np.zeros((1, 3)), 0) for key in ("1HCK", "1HCL")}
    with pytest.raises(ValueError, match="pairs"):
        cdk._screen(None, evaluator, receptors)
    row, metrics = cdk._screen(None, evaluator, receptors, donorless=True)
    assert row["contacts"]["1HCK"] == [None] + [[]] * 95
    for info in metrics.values():
        assert study.prior._read_length(
            info["donor_distances"], "donor_distances"
        ).shape == (96, 0)
    selection = study._choices({**row, "measurements": metrics})
    assert selection["reserved"] == selection["contact_first"] == [1, 2, 3, 4, 5]
    assert selection["available_contacts"] == 0


def test_ccd_reader_preserves_nitrile_without_editing_archived_helper(
    tmp_path, monkeypatch
):
    path = tmp_path / "helpers" / "reader.py"
    path.parent.mkdir()
    raw = b"_BOND_ORDERS = {}\ndef ccd_graph():\n    return _BOND_ORDERS['TRIP']\n"
    path.write_bytes(raw)
    monkeypatch.setitem(study.cdk._HELPERS, path.name, sha256(raw).hexdigest())
    assert study.cdk._helper(tmp_path, path.name, "ccd_graph")() == Chem.BondType.TRIPLE
    assert path.read_bytes() == raw


def test_incomplete_or_changed_choices_stop_before_readback(tmp_path, monkeypatch):
    path = tmp_path / "plan.json"
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="Digest mismatch"):
        study._readback(tmp_path / "absent", tmp_path, "0" * 64, tmp_path)
    monkeypatch.setattr(study, "_panel", lambda: {"A": ("test", "A", 1)})
    row = _screen()
    row["inspection"] = study._choices(row)
    row["inspection"]["reserved"] = []
    file = tmp_path / "original" / "orders.json"
    file.parent.mkdir()
    study.cdk._write(file, {"A": row})
    pins = {k: sha256(file.read_bytes()).hexdigest() for k in study.placement._ARMS}
    study.cdk._write(path, study._plan(pins, {}))
    with pytest.raises(ValueError, match="Changed choices"):
        study._readback(
            tmp_path / "absent",
            tmp_path,
            sha256(path.read_bytes()).hexdigest(),
            tmp_path,
        )
