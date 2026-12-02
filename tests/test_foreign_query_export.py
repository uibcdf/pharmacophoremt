import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pytest

from pharmacophoremt import Pharmacophore, io
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.smonitor.exceptions import ProjectionLossError
from pharmacophoremt._private.smonitor.warnings import ProjectionLossWarning
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import Sphere, SphereAndVector


@pytest.fixture(params=["json", "pml"])
def foreign_export(request):
    return (
        io.to_pharmer if request.param == "json" else io.to_ligandscout
    ), request.param


def test_foreign_export_preserves_sphere_and_oblique_direction(
    foreign_export, tmp_path
):
    write, extension = foreign_export
    destination = tmp_path / f"query.{extension}"
    model = Pharmacophore()
    center = "[0.123456,0.2,-0.3] nm"
    model.add_interaction_site(
        InteractionSite(Sphere(center, "0.0000012 nm"), "hydrophobicity")
    )
    model.add_interaction_site(
        InteractionSite(SphereAndVector(center, "0.21 nm", [3, 4, 0]), "hb donor")
    )
    write(model, str(destination))
    if extension == "json":
        sphere, donor = json.loads(destination.read_bytes())["points"]
        assert sphere["name"] == "Hydrophobic" and sphere["vector_on"] == 0
        assert donor["name"] == "HydrogenDonor" and donor["vector_on"] == 1
        assert sphere["radius"] == pytest.approx(0.000012)
        assert [donor[axis] for axis in "xyz"] == pytest.approx([1.23456, 2, -3])
        assert [donor["svector"][axis] for axis in "xyz"] == pytest.approx(
            [0.6, 0.8, 0]
        )
    else:
        sphere, donor = ET.parse(destination).getroot().findall("feature")
        assert sphere.get("type") == "H" and sphere.find("direction") is None
        assert donor.get("type") == "HBD"
        assert float(sphere.find("position").get("tolerance")) == pytest.approx(
            0.000012
        )
        assert [
            float(donor.find("position").get(axis)) for axis in "xyz"
        ] == pytest.approx([1.23456, 2, -3])
        assert [
            float(donor.find("direction").get(axis)) for axis in "xyz"
        ] == pytest.approx([0.6, 0.8, 0])
    sphere, donor = io.load(str(destination)).interaction_sites
    assert sphere.direction is None
    assert puw.get_value(sphere.radius, to_unit="nm") == pytest.approx(0.0000012)
    np.testing.assert_allclose(
        puw.get_value(donor.direction, to_unit="dimensionless"), [0.6, 0.8, 0]
    )


@pytest.mark.parametrize(
    ("features", "essential", "weight", "field"),
    [
        (["hb donor", "hb acceptor"], True, 1, "features"),
        ("hb donor", False, 1, "essential"),
        ("hb donor", True, 0.4, "weight"),
        ("included volume", False, 0.4, "essential"),
    ],
)
def test_foreign_export_refuses_losses_before_touching_files(
    foreign_export, tmp_path, features, essential, weight, field
):
    write, extension = foreign_export
    model = Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Sphere("[0,0,0] nm", "0.2 nm"), features, essential=essential, weight=weight
        )
    )
    destination = tmp_path / f"query.{extension}"
    with pytest.raises(ProjectionLossError, match=field):
        write(model, str(destination))
    assert not destination.exists()
    destination.write_bytes(b"original bytes")
    with pytest.raises(ProjectionLossError):
        write(model, str(destination))
    assert destination.read_bytes() == b"original bytes"


def test_foreign_export_recovers_from_failed_replace(
    foreign_export, tmp_path, monkeypatch
):
    write, extension = foreign_export
    model = Pharmacophore()
    model.add_interaction_site(
        InteractionSite(Sphere("[0,0,0] nm", "0.2 nm"), "hb donor")
    )
    destination = tmp_path / f"query.{extension}"
    destination.write_bytes(b"original bytes")

    def fail(*args):
        raise OSError("injected replace failure")

    monkeypatch.setattr(Path, "replace", fail)
    with pytest.raises(OSError, match="injected replace failure"):
        write(model, str(destination))
    assert destination.read_bytes() == b"original bytes"
    assert list(tmp_path.iterdir()) == [destination]


def test_foreign_export_reports_explicitly_selected_projection(
    foreign_export, tmp_path
):
    write, extension = foreign_export
    destination = tmp_path / f"query.{extension}"
    model = Pharmacophore()
    model.add_interaction_site(
        InteractionSite(
            Sphere("[0,0,0] nm", "0.2 nm"),
            ["hb donor", "hb acceptor"],
            essential=False,
            weight=0.4,
        )
    )
    with pytest.warns(ProjectionLossWarning):
        report = write(model, destination, on_loss="warn", return_report=True)
    assert set(report["losses"]) == {
        "interaction_sites[0].features",
        "interaction_sites[0].essential",
        "interaction_sites[0].weight",
    }
    [site] = io.load(str(destination)).interaction_sites
    assert site.features == ["hb donor"]
    assert site.essential and site.weight == 1
