"""Tests for the molsysviewer_pharmacophoremt addon."""

import importlib
import importlib.metadata
import json
import subprocess
import sys
import time
from contextlib import ExitStack, contextmanager
from functools import wraps
from hashlib import sha256
from inspect import signature
from shutil import copytree

import molsysviewer
import numpy as np
import pytest

from molsysviewer_pharmacophoremt import (
    clear_pharmacophore_elements,
    get_addon,
    lifecycle,
    on_context_action,
    on_disable,
    on_enable,
    pharmacophore_payload,
    render_pharmacophore_elements,
)
from molsysviewer_pharmacophoremt.runtime import (
    PharmacophMTAddonRuntime,
    ensure_runtime,
)
from pharmacophoremt import Pharmacophore, __version__
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.smonitor.exceptions import ArgumentError
from pharmacophoremt.interaction_site import (
    HBAcceptorSphere,
    HBDonorSphereAndVector,
    HydrophobicSphere,
)
from tests.test_prepared_library_recovery import prepared_run as prepared_run
from tests.test_saved_run_comparison import paired as paired
from tests.test_saved_run_comparison import saved as saved

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_pharmacophore():
    pharma = Pharmacophore()
    pharma.interaction_sites.append(
        HBAcceptorSphere(center="[0.1, 0.2, 0.3] nm", radius="0.5 nm")
    )
    pharma.interaction_sites.append(
        HydrophobicSphere(center="[1.0, 1.1, 1.2] nm", radius="0.4 nm")
    )
    pharma.n_interaction_sites = 2
    return pharma


class DummyView:
    def __init__(self):
        self.messages = []
        self.closed = False
        from molsysviewer.shapes import ShapesManager

        self.shapes = ShapesManager(self)

    def _send(self, message):
        self.messages.append(message)

    def _next_shape_tag(self):
        return "dummy-tag"


@pytest.mark.parametrize("skip", [False, True])
@pytest.mark.parametrize("tag", [None, "cached-pharmacophore"])
@pytest.mark.parametrize("directed", [False, True])
def test_cached_model_overlay_reaches_provider_with_explicit_lengths(
    skip, tag, directed
):
    model = _make_pharmacophore()
    model.name = "cached sites"
    kinds = ["hb acceptor", "hydrophobicity"]
    directions = [[0, 0, 0], [0, 0, 0]]
    if directed:
        model.interaction_sites[1] = HBDonorSphereAndVector(
            center="[1.0, 1.1, 1.2] nm", radius="0.4 nm", direction=[0, 2, 0]
        )
        kinds[1] = "hb donor"
        directions[1] = [0, 1, 0]
    view = DummyView()
    with puw.context(standard_units=["pm", "fs", "radians"]):
        assert model.add_to_molsysviewer(view, tag, skip) is None
    (payload,) = view.messages
    assert payload["op"] == "add_pharmacophore_features"
    options = payload["options"]
    assert options["tag"] == (tag or "dummy-tag")
    assert options["name"] == "cached sites"
    assert options["kinds"] == kinds
    np.testing.assert_allclose(options["centers"], [[1, 2, 3], [10, 11, 12]])
    np.testing.assert_allclose(options["radii"], [5, 4])
    assert options["directions"] == directions


# ---------------------------------------------------------------------------
# Addon spec contract
# ---------------------------------------------------------------------------


def test_addon_spec_matches_molsysviewer_contract():
    addon = get_addon()

    assert addon.name == "pharmacophoremt"
    assert addon.package == "pharmacophoremt"
    assert addon.version == __version__
    assert addon.workspaces[0].id == "pharmacophoremt"
    assert addon.workspaces[0].entry_panel == "pharmacophore"
    assert [(p.id, p.title) for p in addon.panels] == [
        ("pharmacophore", "Models"),
        ("build", "Build"),
        ("evaluate", "Evaluate"),
        ("screening", "Screening"),
        ("results", "Results"),
    ]
    assert addon.panels[0].widget_class == (
        "molsysviewer_pharmacophoremt.panels.pharmacophore.PharmacophMTPharmacophorePanel"
    )
    assert addon.context_actions[0].id == "show-pharmacophore"
    assert not addon.workbench_sections
    assert not addon.shape_providers
    assert not addon.export_helpers
    assert {"point", "sphere", "sphere and vector", "disk"}.issubset(
        addon.meta["supported_shapes"]
    )
    entry = addon.context_actions[0].entry
    module, _, attribute = entry.rpartition(".")
    assert callable(getattr(importlib.import_module(module), attribute))


def test_addon_registers_with_molsysviewer_host_registry():
    molsysviewer.addons.clear()
    try:
        molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
        assert molsysviewer.addons.contains("pharmacophoremt") is True
        assert molsysviewer.addons.lifecycle_for("pharmacophoremt") is lifecycle
    finally:
        molsysviewer.addons.clear()


def test_installed_entry_point_discovers_addon_and_lifecycle():
    entries = list(
        importlib.metadata.entry_points(
            group="molsysviewer.addons", name="pharmacophoremt"
        )
    )
    assert len(entries) == 1
    assert entries[0].value == "molsysviewer_pharmacophoremt"
    assert entries[0].load().get_addon() is get_addon()
    molsysviewer.addons.clear()
    try:
        discovered = molsysviewer.addons.discover(include_known_modules=False)
        assert any(spec.name == "pharmacophoremt" for spec in discovered)
        assert molsysviewer.addons.lifecycle_for("pharmacophoremt") is lifecycle
    finally:
        molsysviewer.addons.clear()


@pytest.mark.parametrize("first", ["molsysviewer", "molsysviewer_pharmacophoremt"])
def test_fresh_process_import_order_preserves_discovery(first):
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            f"import {first}\n"
            "import molsysviewer\n"
            "assert molsysviewer.addons.contains('pharmacophoremt')\n"
            "assert not molsysviewer.addons.discovery_failures()\n"
            "assert molsysviewer.addons.lifecycle_for('pharmacophoremt') is not None\n",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "Failed to load add-on" not in result.stderr


# ---------------------------------------------------------------------------
# Lifecycle / runtime
# ---------------------------------------------------------------------------


def test_lifecycle_records_runtime_on_view():
    view = molsysviewer.View()

    on_enable(view)
    runtime = view._pharmacophoremt_addon_runtime
    assert runtime.enabled is True
    assert runtime.workspace == "pharmacophoremt"
    assert runtime.event_log[-1]["event"] == "enable"

    on_context_action(view, "show-pharmacophore", {})
    assert runtime.last_context_action["action_id"] == "show-pharmacophore"

    on_disable(view)
    assert runtime.enabled is False


def test_lifecycle_info_reports_all_handlers():
    info = lifecycle.info()
    assert info["has_on_enable"] is True
    assert info["has_on_disable"] is True
    assert info["has_on_context_action"] is True


def test_ensure_runtime_creates_and_reuses_instance():
    view = molsysviewer.View()

    r1 = ensure_runtime(view)
    r2 = ensure_runtime(view)

    assert r1 is r2
    assert isinstance(r1, PharmacophMTAddonRuntime)
    assert r1.pharmacophore is None


# ---------------------------------------------------------------------------
# Payloads
# ---------------------------------------------------------------------------


def test_pharmacophore_payload_normalizes_interaction_sites():
    pharma = _make_pharmacophore()
    payload = pharmacophore_payload(pharma)

    assert payload["n_sites"] == 2
    assert "hb acceptor" in payload["feature_counts"]
    assert "hydrophobicity" in payload["feature_counts"]
    assert len(payload["sites"]) == 2
    assert payload["sites"][0]["center"] is not None
    assert payload["sites"][0]["radius"] is not None


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------


def test_render_pharmacophore_elements_adds_spheres():
    pharma = _make_pharmacophore()
    view = DummyView()

    result = render_pharmacophore_elements(view, pharma)

    assert result["n_rendered"] == 2
    assert all(r["tag"].startswith("pharmt-site:") for r in result["rendered"])
    assert view.messages[0]["op"] == "add_sphere"
    assert view.messages[1]["op"] == "add_sphere"


def test_render_pharmacophore_elements_marks_a_point_with_visible_radius():
    from pharmacophoremt.interaction_site import IncludedVolumePoint

    pharma = _make_pharmacophore()
    pharma.interaction_sites.append(IncludedVolumePoint(position="[0.0, 0.0, 0.0] nm"))
    pharma.n_interaction_sites += 1

    view = DummyView()
    rendered = render_pharmacophore_elements(view, pharma)
    assert rendered["rendered"][-1]["profile"] == "point marker"
    assert view.messages[-1]["options"]["radius"] == pytest.approx(0.5)


# ---------------------------------------------------------------------------
# Panel widget — pharmacophore panel
# ---------------------------------------------------------------------------


def test_pharmacophore_panel_widget_class_is_resolvable():
    molsysviewer.addons.clear()
    molsysviewer.addons.register(get_addon())
    view = molsysviewer.View()

    try:
        for panel in get_addon().panels:
            widget = view.addons.resolve_panel_widget("pharmacophoremt", panel.id)
            assert widget is not None
            try:
                assert type(widget).__name__ == panel.widget_class.rsplit(".", 1)[1]
                page = "models" if panel.id == "pharmacophore" else panel.id
                assert f'const page = "{page}"' in widget._esm
            finally:
                widget.close()
    finally:
        view.close()
        molsysviewer.addons.clear()
    assert isinstance(widget, molsysviewer.AddonPanelWidget)


def test_pharmacophore_panel_on_mount_pushes_initial_state():
    molsysviewer.addons.clear()
    molsysviewer.addons.register(get_addon())
    view = molsysviewer.View()

    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    sent = []
    widget.send = lambda msg: sent.append(msg)

    widget.on_mount(view)
    molsysviewer.addons.clear()

    assert len(sent) == 1
    state = sent[0]["state"]
    assert state["n_sites"] == 0
    assert state["has_pharmacophore"] is False
    assert state["feature_counts"] == {}
    assert state["status"] == "idle"


def test_pharmacophore_panel_on_mount_with_pharmacophore_shows_counts():
    molsysviewer.addons.clear()
    molsysviewer.addons.register(get_addon())
    view = molsysviewer.View()

    runtime = ensure_runtime(view)
    runtime.pharmacophore = _make_pharmacophore()

    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    sent = []
    widget.send = lambda msg: sent.append(msg)

    widget.on_mount(view)
    molsysviewer.addons.clear()

    state = sent[0]["state"]
    assert state["n_sites"] == 2
    assert state["has_pharmacophore"] is True
    assert "hb acceptor" in state["feature_counts"]


def test_pharmacophore_panel_render_action_with_no_pharmacophore_pushes_error():
    molsysviewer.addons.clear()
    molsysviewer.addons.register(get_addon())
    view = molsysviewer.View()

    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    sent = []
    widget.send = lambda msg: sent.append(msg)

    widget.handle_action(view, "render_pharmacophore", {})
    molsysviewer.addons.clear()

    states = [m for m in sent if m.get("type") == "state"]
    assert states[-1]["state"]["status"] == "error"
    assert "No pharmacophore" in states[-1]["state"]["error"]


def test_pharmacophore_panel_render_action_renders_elements():
    molsysviewer.addons.clear()
    molsysviewer.addons.register(get_addon())
    view = molsysviewer.View()

    runtime = ensure_runtime(view)
    runtime.pharmacophore = _make_pharmacophore()

    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    sent = []
    widget.send = lambda msg: sent.append(msg)

    widget.handle_action(view, "render_pharmacophore", {})
    molsysviewer.addons.clear()

    states = [m for m in sent if m.get("type") == "state"]
    assert states[0]["state"]["status"] == "rendering"
    assert states[-1]["state"]["status"] == "done"

    from molsysviewer_pharmacophoremt.runtime import ensure_runtime as rt

    assert any(e["event"] == "panel_render_pharmacophore" for e in rt(view).event_log)


def test_nondefault_units_preserve_sphere_geometry():
    import numpy as np

    from pharmacophoremt import pyunitwizard as puw

    with puw.context(standard_units=["angstrom", "ps", "degrees"]):
        pharma = Pharmacophore()
        pharma.add_interaction_site(
            HydrophobicSphere(center="[1,2,3] angstrom", radius="0.5 nm")
        )
        record = pharmacophore_payload(pharma)["sites"][0]
        assert record["length_unit"] == "nm"
        assert record["radius"] == pytest.approx(0.5, rel=1e-14, abs=1e-14)
        np.testing.assert_allclose(record["center"], [0.1, 0.2, 0.3])
        view = DummyView()
        render_pharmacophore_elements(view, pharma)
    message = view.messages[-1]["options"]
    np.testing.assert_allclose(message["center"], [1, 2, 3])
    assert message["radius"] == pytest.approx(5, rel=1e-14, abs=1e-14)


def test_invalid_cached_zero_radius_is_rejected_without_replacing_the_scene():
    from pharmacophoremt import pyunitwizard as puw

    view = DummyView()
    model = _make_pharmacophore()
    render_pharmacophore_elements(view, model)
    before = view.messages.copy()
    tags = ensure_runtime(view).rendered_tags.copy()
    model.interaction_sites[0].shape.radius = puw.quantity(0, "nm")
    with pytest.raises(ArgumentError, match="positive length"):
        render_pharmacophore_elements(view, model)
    assert view.messages == before
    assert ensure_runtime(view).rendered_tags == tags


def test_repeated_render_and_clear_preserve_unrelated_shapes():
    view = DummyView()
    view.shapes.add_sphere(tag="unrelated")
    first = render_pharmacophore_elements(view, _make_pharmacophore())
    second = render_pharmacophore_elements(view, _make_pharmacophore())
    assert first["n_rendered"] == second["n_rendered"] == 2
    assert len(ensure_runtime(view).rendered_tags) == 2
    assert clear_pharmacophore_elements(view) == 2
    assert clear_pharmacophore_elements(view) == 0
    clears = [m for m in view.messages if m.get("op") == "clear_shapes_by_tag"]
    assert [m["tag"] for m in clears] == ["pharmt-site:0", "pharmt-site:1"] * 2
    assert not ensure_runtime(view).rendered_tags


@pytest.mark.parametrize("empty_model", [False, True])
def test_failed_clear_is_reported_and_remains_retryable(monkeypatch, empty_model):
    view = molsysviewer.View()
    runtime = ensure_runtime(view)
    runtime.pharmacophore = _make_pharmacophore()
    render_pharmacophore_elements(view, runtime.pharmacophore)
    if empty_model:
        runtime.pharmacophore = Pharmacophore()
    from molsysviewer_pharmacophoremt import PharmacophMTPharmacophorePanel

    widget = PharmacophMTPharmacophorePanel()
    sent = []
    widget.send = lambda msg: sent.append(msg)
    original = view.shapes.clear

    def fail(*args, **kwargs):
        raise RuntimeError("controlled shape deletion failure")

    monkeypatch.setattr(view.shapes, "clear", fail)
    widget.handle_action(view, "clear_pharmacophore", {})
    assert sent[-1]["state"]["status"] == "error"
    assert "deletion failure" in sent[-1]["state"]["error"]
    assert sent[-1]["state"]["has_pharmacophore"] is True
    assert sent[-1]["state"]["payload_error"] is False
    assert len(runtime.rendered_tags) == 2
    assert not any(e["event"] == "panel_clear_pharmacophore" for e in runtime.event_log)
    monkeypatch.setattr(view.shapes, "clear", original)
    assert clear_pharmacophore_elements(view) == 2


def test_disabling_addon_removes_its_rendered_tags():
    view = DummyView()
    on_enable(view)
    render_pharmacophore_elements(view, _make_pharmacophore())
    on_disable(view)
    assert not ensure_runtime(view).enabled
    assert not ensure_runtime(view).rendered_tags


def test_panel_refresh_reads_current_model_and_preserves_payload_errors():
    from molsysviewer_pharmacophoremt import PharmacophMTPharmacophorePanel

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    view = molsysviewer.View()
    runtime = ensure_runtime(view)
    widget = PharmacophMTPharmacophorePanel()
    sent = []
    widget.send = lambda msg: sent.append(msg) if msg.get("type") == "state" else None
    widget.handle_action(view, "refresh_pharmacophore", {})
    assert sent[-1]["state"]["n_sites"] == 0
    assert sent[-1]["state"]["has_pharmacophore"] is False
    assert sent[-1]["state"]["payload_error"] is False
    runtime.pharmacophore = Pharmacophore()
    widget.handle_action(view, "refresh_pharmacophore", {})
    assert sent[-1]["state"]["has_pharmacophore"] is True
    assert sent[-1]["state"]["n_sites"] == 0
    assert sent[-1]["state"]["status"] == "idle"
    assert sent[-1]["state"]["payload_error"] is False
    runtime.pharmacophore = _make_pharmacophore()
    widget.handle_action(view, "refresh_pharmacophore", {})
    assert sent[-1]["state"]["n_sites"] == 2
    assert sent[-1]["state"]["has_pharmacophore"] is True
    runtime.pharmacophore = object()
    widget.handle_action(view, "refresh_pharmacophore", {})
    assert sent[-1]["state"]["status"] == "error"
    assert sent[-1]["state"]["has_pharmacophore"] is True
    assert sent[-1]["state"]["error"]
    assert sent[-1]["state"]["payload_error"] is True
    widget.handle_action(view, "clear_pharmacophore", {})
    assert sent[-1]["state"]["status"] == "error"
    assert sent[-1]["state"]["payload_error"] is True
    assert sent[-1]["state"]["error"]


def test_native_revision_reopens_once_and_keeps_caller_owned_shapes(tmp_path):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    view = molsysviewer.View()
    view.shapes.add_sphere(tag="unrelated")
    workspace = view.addons.pharmacophoremt
    original = workspace.models.add(_make_pharmacophore())
    variant = workspace.models.edit(original, site_indices=0, radius="0.8 nm")
    target = tmp_path / "query.json"
    workspace.models.save(variant, target)
    reopened = workspace.models.open(target)
    assert workspace.models.open(target) == reopened
    assert view.shapes.contains("unrelated")
    assert len(view.shapes.tags()) == 3
    assert puw.get_value(
        workspace.models.get(original).interaction_sites[0].radius, to_unit="nm"
    ) == pytest.approx(0.5)
    assert puw.get_value(
        workspace.models.get(reopened).interaction_sites[0].radius, to_unit="nm"
    ) == pytest.approx(0.8)
    workspace.scene.remove(reopened)
    assert view.shapes.tags() == ["unrelated"]


@pytest.mark.parametrize("linked", [False, True], ids=["detached", "linked"])
def test_show_draws_cached_sites_with_the_requested_palette(linked):
    import molsysmt as msm

    from pharmacophoremt._depdigest import MAPPING
    from phmt_test_support.absence_inputs import system

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    model = _make_pharmacophore()
    coordinates = [[[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]]]
    source = system("CCC", coordinates[0]) if linked else None
    model.molecular_system = source
    palette = {"hb acceptor": "#112233", "hydrophobicity": "#abcdef"}

    with model.show(palette) as view:
        assert isinstance(view, molsysviewer.View)
        form = msm.get_form(view)
        assert form == "molsysviewer.View"
        assert MAPPING[form.replace(".", "_")] == "molsysviewer"
        records = view.shapes.info()
        assert [record["color"] for record in records] == ["#112233", "#abcdef"]
        np.testing.assert_allclose(
            [puw.get_value(record["center"], to_unit="nm") for record in records],
            [[0.1, 0.2, 0.3], [1.0, 1.1, 1.2]],
        )
        np.testing.assert_allclose(
            [puw.get_value(record["radius"], to_unit="nm") for record in records],
            [0.5, 0.4],
        )
        if linked:
            np.testing.assert_allclose(
                puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="nm"),
                coordinates,
            )
        else:
            assert view.molsys is None
    assert model.molecular_system is source
    if linked:
        np.testing.assert_allclose(
            puw.get_value(msm.get(source, coordinates=True), to_unit="nm"),
            coordinates,
        )


def test_existing_view_receives_overlay_even_when_another_member_is_active():
    with (
        molsysviewer.View() as active,
        molsysviewer.View() as target,
        molsysviewer.Viewer(active, target) as viewer,
    ):
        _make_pharmacophore().add_to_molsysviewer(target, tag="cached-query")
        assert target.shapes.info("cached-query")["tag"] == "cached-query"
        assert active.shapes.info() == []
        assert viewer.active_view is active


def test_linked_show_and_native_ligand_workflow():
    from tests.test_reference_ligand import benzene

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    source = benzene()
    direct = _make_pharmacophore()
    direct.molecular_system = source
    with direct.show("pharmacophoremt") as view:
        assert view.molsys.get_n_atoms() == 6
        workspace = view.addons.pharmacophoremt
        (linked_overlay,) = workspace._overlays.values()
        assert len(linked_overlay["records"]) == direct.n_interaction_sites
        model = workspace.modeler.from_ligand(
            selection="all", features=["aromatic ring"]
        )
        assert model.interaction_sites[0].shape_name == "disk"
        key = workspace.models.add(model)
        assert workspace.scene.show(key) == key
        assert workspace._overlays[key]["records"][0]["profile"] == "disk outline"
        report = workspace.screening.evaluate(key, selection="all")
        assert report["status"] == "matched"
        assert report["assignments"][0]["atom_indices"] == list(range(6))


def test_binding_site_import_retains_detached_evidence_without_display(monkeypatch):
    from molsysviewer_pharmacophoremt import workspace as workspace_module

    def reader(site_json, hypothesis_json):
        if hypothesis_json != "exact":
            raise ValueError("Supply the exact saved hypothesis bytes.")
        return _make_pharmacophore(), {
            "site": {"content_sha256": site_json},
            "association": {
                "region": {"projection": {"entries": [{"source_atom_indices": [1]}]}},
                "recognition": {
                    "evaluation": {"selected_atom_indices": [0, 1, 2]},
                    "retained": [{"source_atom_indices": [1, 0]}],
                },
            },
            "current_assessment": "not_performed",
        }

    monkeypatch.setattr(workspace_module, "_read_binding_site", reader)
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        workspace = view.addons.pharmacophoremt
        view.shapes.add_sphere(tag="caller")
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        files = {"site_json": "site", "hypothesis_json": "altered"}
        widget.handle_action(view, "import_binding_site", files)
        assert "exact saved hypothesis" in replies[-1]["binding_site_status"]
        assert replies[-1]["models"] == []
        files["hypothesis_json"] = "exact"
        widget.handle_action(view, "import_binding_site", files)
        key = replies[-1]["selected"]
        assert "Original region atoms [1]" in replies[-1]["binding_site_status"]
        assert (
            "Recognition context atoms [0, 1, 2]" in replies[-1]["binding_site_status"]
        )
        assert (
            "Retained projection source atoms [[1, 0]]"
            in replies[-1]["binding_site_status"]
        )
        assert view.shapes.tags() == ["caller"]
        report = workspace.models.describe(key)["binding_site"]
        assert report["current_assessment"] == "not_performed"
        report["association"].clear()
        assert workspace.models.describe(key)["binding_site"]["association"]
        widget.handle_action(view, "import_binding_site", files)
        assert replies[-1]["selected"] == key
        assert len(replies[-1]["models"]) == 1
        files["hypothesis_json"] = "altered"
        widget.handle_action(view, "import_binding_site", files)
        assert "exact saved hypothesis" in replies[-1]["binding_site_status"]
        assert len(replies[-1]["models"]) == 1
        widget.handle_action(view, "show_model", {"model_id": key})
        assert len(view.shapes.tags()) == 3


@pytest.mark.parametrize("export_route", ["download", "save"])
def test_reopen_a_saved_variant_reuses_the_original_revision_and_glyphs(
    tmp_path, export_route
):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        ph = view.addons.pharmacophoremt
        original = ph.models.add(_make_pharmacophore())
        variant = ph.models.edit(original, site_indices=0, radius="0.2 nm")
        ph.scene.show(variant)
        view.shapes.add_sphere(center="[0,0,0] nm", radius="0.1 nm", tag="caller")
        before = view.shapes.tags()
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        if export_route == "download":
            widget.handle_action(view, "save_model", {"model_id": variant})
            text = replies[-1]["download"]
        else:
            path = tmp_path / "variant.json"
            ph.models.save(variant, path)
            text = path.read_text()
        for _ in range(2):
            widget.handle_action(view, "open_model", {"text": text})
            assert replies[-1]["selected"] == variant
            assert view.shapes.tags() == before
        assert list(ph._models) == [original, variant]


def test_studio_placement_then_review_and_evaluate(tmp_path, monkeypatch):
    import molsysmt as msm

    from tests.test_reference_ligand import benzene

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    source = benzene()
    coordinates = puw.get_value(msm.get(source, coordinates=True), to_unit="nm")
    source.structures.append(coordinates=puw.quantity(coordinates + 0.5, "nm"))
    view = msm.view(source, viewer="MolSysViewer")
    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    replies = []
    widget.send = replies.append
    widget.on_mount(view)
    widget.handle_action(
        view,
        "review_build",
        {
            "model_id": None,
            "selection": "all",
            "chemical_state": "reference",
        },
    )
    assert "6 atoms" in replies[-1]["result"]
    token = replies[-1]["review"]
    widget.handle_action(view, "confirm_source", {"review": token})
    key = replies[-1]["selected"]
    widget.handle_action(
        view,
        "review_evaluate",
        {
            "model_id": key,
            "selection": "all",
            "chemical_state": "reference",
            "source_snapshot": str(tmp_path / "pose.h5msm"),
        },
    )
    widget.handle_action(view, "confirm_source", {"review": replies[-1]["review"]})
    assert "matched · fit" in replies[-1]["result"]
    recipe = replies[-1]["recipe"]
    portable = replies[-1]["source_recipe"]
    assert portable["query"]["json"] == view.addons.pharmacophoremt.models.export_json(
        key
    )
    assert portable["options"]["selection"] == list(range(6))
    snapshot = tmp_path / "pose.h5msm"
    assert snapshot.is_file()
    screening = view.addons.pharmacophoremt.screening
    placed = screening.last_panel_evaluation()
    assert placed["model_id"] == key
    assert placed["query_sha256"] == portable["query"]["sha256"]
    assert placed["source_recipe"] == portable
    assert placed["report"]["status"] == "matched"
    placed["report"]["status"] = "mutated locally"
    assert screening.last_panel_evaluation()["report"]["status"] == "matched"
    assert key not in recipe
    with msm.view(benzene(), viewer="MolSysViewer") as receiver:
        namespace = {"view": receiver}
        exec(recipe, namespace)
        assert namespace["report"]["status"] == "matched"
        assert namespace["report"]["selected_atom_indices"] == list(range(6))
    widget.handle_action(view, "confirm_source", {"review": token})
    assert "Review the current" in replies[-1]["message"]
    widget.handle_action(
        view,
        "review_evaluate",
        {
            "model_id": key,
            "selection": "all",
            "chemical_state": "reference",
        },
    )
    widget.handle_action(
        view,
        "confirm_source",
        {"review": replies[-1]["review"], "model_id": "another-query"},
    )
    assert "Review the currently selected query" in replies[-1]["message"]
    assert screening.last_panel_evaluation()["model_id"] == key
    widget.handle_action(
        view,
        "review_evaluate",
        {"model_id": key, "selection": "all", "chemical_state": "reference"},
    )
    review = replies[-1]["review"]
    view.set_structure(1)
    widget.handle_action(view, "confirm_source", {"review": review, "model_id": key})
    assert (
        "Review the current system, structure and selection" in replies[-1]["message"]
    )
    assert replies[-1]["result"] == replies[-1]["message"]
    assert replies[-1]["review"] is None
    assert screening.last_panel_evaluation()["source_recipe"] == portable
    view.set_structure(0)
    tags = view.shapes.tags()

    def fail_to_draw(*args, **kwargs):
        raise RuntimeError("Test ring rendering failure")

    with monkeypatch.context() as patch:
        patch.setattr(view.shapes, "add_rings", fail_to_draw)
        widget.handle_action(view, "show_model", {"model_id": key})
        assert "Test ring rendering failure" in replies[-1]["message"]
        assert view.shapes.tags() == tags
        assert screening.last_panel_evaluation()["source_recipe"] == portable
    widget.handle_action(view, "show_model", {"model_id": key})
    assert replies[-1]["selected"] == key
    assert len(view.shapes.tags()) == len(tags)
    widget.on_unmount(view)
    widget.on_mount(view)
    widget.handle_action(view, "refresh_pharmacophore", {})
    assert portable["query"]["sha256"] in replies[-1]["last_placed"]
    assert "structure 0" in replies[-1]["last_placed"]
    with molsysviewer.View() as receiver:
        other = receiver.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        result = []
        other.send = result.append
        relocated = snapshot.rename(tmp_path / "retained.h5msm")
        values = {
            "text": json.dumps(portable),
            "base_dir": str(tmp_path),
            "replay_request": 8,
        }
        other.handle_action(receiver, "replay_recipe", values)
        assert "pose.h5msm · missing" in result[-1]["replay_result"]["text"]
        other.handle_action(
            receiver, "replay_recipe", {**values, "paths": {"source": str(relocated)}}
        )
        assert "matched · fit" in result[-1]["replay_result"]["text"]
        assert not receiver.addons.pharmacophoremt._models
        assert not receiver.shapes.tags()
        raw = relocated.read_bytes()
        relocated.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
        other.handle_action(
            receiver, "replay_recipe", {**values, "paths": {"source": str(relocated)}}
        )
        assert "pose.h5msm · changed" in result[-1]["replay_result"]["text"]
    widget.handle_action(
        view,
        "review_receptor",
        {
            "model_id": None,
            "selection": "all",
            "chemical_state": "reference",
            "donor_distances": ["0.28 nm"],
            "aromatic_distances": ["0.35 nm"],
            "radius": "0.15 nm",
            "max_hypotheses": 1,
        },
    )
    widget.handle_action(view, "confirm_source", {"review": replies[-1]["review"]})
    assert any(
        "1 hypotheses" in msg.get("result", "") and "2 possible" in msg["result"]
        for msg in replies
    )
    widget.on_unmount(view)


def test_molecular_center_and_distinct_geometry_reach_provider():
    import molsysmt as msm

    from tests.test_reference_ligand import benzene

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    view = msm.view(benzene(), viewer="MolSysViewer")
    work = view.addons.pharmacophoremt
    donor = work.models.add_site(
        "sphere and vector",
        "hb donor",
        selection=[0],
        direction=[0, 0, 2],
        radius="0.2 nm",
    )
    site = work.models.get(donor).interaction_sites[0]
    assert site.metadata["anchor"]["atom_indices"] == [0]
    np.testing.assert_allclose(puw.get_value(site.center, to_unit="nm"), [0.14, 0, 0])
    work.scene.show(donor)
    assert [row["profile"] for row in work._overlays[donor]["records"]] == [
        "sphere",
        "direction marker",
    ]
    cylinder = work.models.add_site(
        "cylinder",
        "included volume",
        start="[0,0,0] nm",
        end="[0,0,1] nm",
        radius="0.2 nm",
    )
    work.scene.show(cylinder)
    assert work._overlays[cylinder]["records"][0]["profile"] == "cylinder"
    view.close()


def test_focus_site_uses_the_current_visible_primary_shape(monkeypatch):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        ph = view.addons.pharmacophoremt
        marker = view.shapes.add_sphere(
            center="[0,0,0] nm", radius="0.1 nm", tag="caller-marker"
        )
        donor = ph.models.add_site(
            "sphere and vector",
            "hb donor",
            center="[1,2,3] nm",
            radius="0.2 nm",
            direction=[1, 0, 0],
        )
        key = ph.models.add_site(
            "disk",
            "aromatic ring",
            center="[2,3,4] nm",
            radius="0.3 nm",
            normal=[0, 0, 1],
            model_id=donor,
        )
        overlay = ph.scene.show(key)
        shapes = {
            row["kind"]: row["tag"]
            for row in view.shapes.info()
            if row["owner"] == "pharmacophoremt"
        }
        primary = view.shapes.set_tag(shapes["sphere"], "renamed-donor")
        ring = view.shapes.get(shapes["rings"])
        taken = []

        def record_focus(shape):
            taken.append(shape)

        monkeypatch.setattr(type(primary), "focus", record_focus)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        tags_before = view.shapes.tags()

        assert ph.scene.focus_site(overlay, 0, skip_digestion=True) is None
        widget.handle_action(
            view, "focus_overlay_site", {"overlay_id": overlay, "site_index": 1}
        )
        assert taken == [primary, ring]
        assert replies[-1]["overlay_status"] == "Focused site 1."
        assert view.shapes.tags() == tags_before

        view.shapes.hide(primary.tag)
        widget.handle_action(
            view, "focus_overlay_site", {"overlay_id": overlay, "site_index": 0}
        )
        assert replies[-1]["overlay_status"] == "Show this site before focusing it."
        assert view.shapes.info(shapes["displacement-vectors"])["visible"]
        view.shapes.delete(primary.tag)
        view.shapes.add_sphere(
            center="[0,0,0] nm", radius="0.1 nm", tag="renamed-donor"
        )
        with pytest.raises(ValueError, match="Show this site"):
            ph.scene.focus_site(overlay, 0)
        with pytest.raises(ValueError, match="nonnegative overlay site index"):
            ph.scene.focus_site(overlay, True)
        assert taken == [primary, ring]
        assert view.shapes.get(marker.tag) is marker
        assert ph.models.describe(key)["n_sites"] == 2


def test_overlay_actions_follow_scene_history_with_provider_references(monkeypatch):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        ph = view.addons.pharmacophoremt
        first, second = (
            ph.models.add_site(
                "sphere", "hb acceptor", name=name, center=center, radius="0.2 nm"
            )
            for name, center in (
                ("Primary", "[0, 0, 0] nm"),
                ("Secondary", "[0.8, 0, 0] nm"),
            )
        )
        view.shapes.add_sphere(tag="caller")
        ph.scene.show(first)
        ph.scene.show(second)
        primary = ph._overlays[first]["records"][0]["layer"]
        secondary = ph._overlays[second]["records"][0]["layer"]
        renamed = view.shapes.set_tag(primary.tag, "renamed-primary")
        assert renamed is primary
        view.shapes.delete(renamed.tag)
        assert view.history.undo()
        restored = view.shapes.get(renamed.tag)
        assert restored is not None and restored is not primary
        assert view.shapes.get(secondary.tag) is not secondary
        if hasattr(view.shapes, "resolve"):
            witness = view.shapes.get(secondary.tag)
            assert view.shapes.resolve(primary.reference) is restored
            assert view.shapes.resolve(secondary.reference) is witness
            focused = []

            def record_focus(shape):
                focused.append(shape)

            monkeypatch.setattr(type(restored), "focus", record_focus)
            ph.scene.focus_site(first, 0)
            ph.scene.focus_site(second, 0)
            assert focused == [restored, witness]
            assert view.history.redo()
            assert view.shapes.resolve(primary.reference) is None
            redo_witness = view.shapes.resolve(secondary.reference)
            assert redo_witness is not None and redo_witness is not witness
            assert view.history.undo()
            ph.scene.set_visible(first, False, site_index=0)
            assert not view.shapes.resolve(primary.reference).info()["visible"]
            assert view.shapes.resolve(secondary.reference).info()["visible"]
            ph.scene.set_visible(first, True, site_index=0)
            assert view.shapes.resolve(primary.reference).info()["visible"]
            view.shapes.delete(renamed.tag)
            with view.attributed_to("pharmacophoremt"):
                replacement = view.shapes.add_sphere(
                    tag=renamed.tag,
                    center="[0, 0, 0] nm",
                    radius="0.2 nm",
                    layer_tag=primary.layer_tag,
                )
            assert replacement.reference != primary.reference
            with pytest.raises(ValueError, match="Show this site"):
                ph.scene.focus_site(first, 0)
            with pytest.raises(ValueError, match="no graphics"):
                ph.scene.set_visible(first, False, site_index=0)
            ph.scene.show(first)
            new = ph._overlays[first]["records"][0]["layer"]
            assert new.reference != replacement.reference
            ph.scene.remove(first)
            assert view.shapes.resolve(new.reference) is None
            assert view.shapes.get(renamed.tag) is replacement
            assert set(view.shapes.tags()) == {"caller", secondary.tag, renamed.tag}
            return

        scene_snapshot = view.export_state()
        for action in (
            lambda: ph.scene.focus_site(first, 0),
            lambda: ph.scene.set_visible(first, False, site_index=0),
            lambda: ph.scene.remove(first),
            lambda: ph.scene.show(first),
        ):
            with pytest.raises(
                ValueError, match="Studio restored or replaced graphics"
            ):
                action()
            assert view.export_state() == scene_snapshot
            assert view.history.can_redo()
        view.shapes.delete(restored.tag)
        ph.scene.show(first)
        new = ph._overlays[first]["records"][0]["layer"]
        assert new.tag not in {primary.tag, secondary.tag, "caller"}
        assert set(view.shapes.tags()) == {"caller", secondary.tag, new.tag}
        assert len(ph._models) == 2


def test_site_center_picks_keep_the_registered_revision_and_reject_stale_glyphs():
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        view.addons.enable("pharmacophoremt")
        ph = view.addons.pharmacophoremt
        key = ph.models.add_site(
            "sphere", "hb donor", center="[-2, 0, 0] nm", radius="0.2 nm"
        )
        key = ph.models.add_site(
            "sphere", "hb donor", center="[2, 0, 0] nm", radius="0.2 nm", model_id=key
        )
        key = ph.models.edit(key, site_indices=[1], weight=2.0)
        if not ph.scene._supports_site_picking(view):
            with pytest.raises(RuntimeError, match="no keyed site picking"):
                ph.scene.show_site_centers(key)
            assert not view.shapes.tags()
            return

        view.shapes.add_sphere(tag="caller")
        ph.scene.show(key)
        existing = set(view.shapes.tags())
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        messages = []
        widget.send = messages.append
        widget.on_mount(view)
        widget.handle_action(view, "show_site_centers", {"model_id": key})
        assert messages[-1]["site_centers_active"]
        assert messages[-1]["picked_site"] is None

        def projection():
            (options,) = [
                row["options"]
                for row in view.build_popup_scene_snapshot("canvas")
                if row.get("options", {}).get("site_keys") == ["0", "1"]
            ]
            return options

        def click(options, index):
            view._handle_frontend_event(
                {
                    "event": "interaction_click",
                    "kind": "shape",
                    "atom_indices": [],
                    "entity_ref": options["site_keys"][index],
                    "site_pick": {**options["site_pick"], "index": index},
                }
            )

        original = projection()
        reference = original["site_pick"]["shape_reference"]
        click(original, 1)
        picked = ph.scene.last_picked_site()
        assert picked["model_id"] == key and picked["site_index"] == 1
        assert picked["weight"] == 2.0
        assert picked == messages[-1]["picked_site"]
        picked["weight"] = 99
        assert ph.scene.last_picked_site()["weight"] == 2.0
        view.shapes.delete(original["tag"])
        assert view.history.undo()
        restored = projection()
        assert restored["site_pick"]["shape_reference"] == reference
        click(original, 0)
        assert ph.scene.last_picked_site()["site_index"] == 1
        click(restored, 0)
        assert ph.scene.last_picked_site()["site_index"] == 0
        ph.scene.show_site_centers(key)
        click(restored, 1)
        assert ph.scene.last_picked_site() is None
        widget.handle_action(view, "clear_site_centers", {})
        assert not messages[-1]["site_centers_active"]
        assert ph.scene._pick_site_center not in view._click_callbacks
        assert set(view.shapes.tags()) == existing
        widget.on_unmount(view)
        cylinder = ph.models.add_site(
            "cylinder",
            "included volume",
            start="[0, 0, 0] nm",
            end="[0, 0, 1] nm",
            radius="0.2 nm",
        )
        reference = ph.scene.show_site_centers(cylinder)
        marker = view.shapes.resolve(reference)
        (options,) = [
            row["options"]
            for row in view.build_popup_scene_snapshot("canvas")
            if row.get("options", {}).get("tag") == marker.tag
        ]
        np.testing.assert_allclose(options["centers"], [[0.0, 0.0, 5.0]])
        click(options, 0)
        assert ph.scene.last_picked_site()["model_id"] == cylinder
        view.addons.disable("pharmacophoremt")
        assert ph.scene._pick_site_center not in view._click_callbacks
        assert ph.scene.last_picked_site() is None
        assert view.shapes.tags() == ["caller"]


def _confirm_placement(view, identifier, *, structure_index=None):
    view._handle_frontend_event(
        {
            "event": "point_placement_confirmed",
            "placement_id": identifier,
            "structure_index": structure_index,
            "position": [3.0, -4.0, 2.0],
            "unit": "angstrom",
        }
    )


def test_canvas_placement_cannot_commit_on_another_view():
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with (
        molsysviewer.View() as first,
        molsysviewer.View() as second,
        molsysviewer.Viewer(first, second) as viewer,
    ):
        for view in viewer.views:
            view.addons.enable("pharmacophoremt")
            view._handle_frontend_event(
                {"event": "ready", "capabilities": {"point_placement": [1]}}
            )
        source = first.addons.pharmacophoremt
        target = second.addons.pharmacophoremt
        plane = {"plane_point": "[0, 0, 2] angstrom", "plane_normal": [0, 0, 1]}
        commits = []
        draft = source.models.place_site(
            "point", "hb donor", on_commit=commits.append, **plane
        )
        viewer.activate_view(second)
        other = target.models.place_site(
            "point", "hb donor", on_commit=commits.append, **plane
        )

        _confirm_placement(second, draft)
        first.addons.manager.point_placement.cancel(draft)
        _confirm_placement(first, draft)
        assert not commits and not source._models and not target._models

        _confirm_placement(second, other)
        assert len(commits) == 1 and list(target._models) == commits
        assert not source._models


@pytest.mark.parametrize("loaded", [False, True], ids=["empty", "loaded"])
def test_canvas_placement_commits_one_native_revision(loaded):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.demo["pentalanine"] if loaded else molsysviewer.View() as view:
        view.addons.enable("pharmacophoremt")
        ph = view.addons.pharmacophoremt
        placement = getattr(view.addons.manager, "point_placement", None)
        original = ph.models.add_site("point", "hb donor", position="[0, 0, 0] nm")
        plane = {"plane_point": "[0, 0, 200] pm", "plane_normal": [0, 0, 1]}
        if placement is None:
            with pytest.raises(RuntimeError, match="no work-plane placement"):
                ph.models.place_site("point", "hb donor", **plane)
            assert list(ph._models) == [original]
            return
        view._handle_frontend_event(
            {"event": "ready", "capabilities": {"point_placement": [1]}}
        )
        commits = []

        def confirm(identifier):
            index = view.current_structure_index if loaded else None
            _confirm_placement(view, identifier, structure_index=index)

        def start(direction):
            return ph.models.place_site(
                "sphere and vector",
                "hb donor",
                model_id=original,
                radius="150 pm",
                direction=direction,
                on_commit=commits.append,
                **plane,
            )

        before = view.export_state()
        direction = [1, 0, 0]
        cancelled = start(direction)
        replacement = start(direction)
        placement.cancel(cancelled)
        confirm(cancelled)
        assert not commits and list(ph._models) == [original]
        assert view.export_state() == before
        with pytest.raises(ArgumentError, match="positive length"):
            ph.models.place_site("sphere", "hb donor", radius="0 nm", **plane)
        direction[:] = [0, 1, 0]
        units = ["pm", "fs", "K", "mole", "dalton", "e", "kJ/mol", "radians"]
        with puw.context(default_form="pint", standard_units=units):
            confirm(replacement)
        confirm(replacement)
        (created,) = commits
        assert ph.models.get(original).n_interaction_sites == 1
        expected = ph.models.add_site(
            "sphere and vector",
            "hb donor",
            model_id=original,
            center="[0.3, -0.4, 0.2] nm",
            radius="0.15 nm",
            direction=[1, 0, 0],
        )
        actual_site = ph.models.get(created).interaction_sites[1]
        expected_site = ph.models.get(expected).interaction_sites[1]
        np.testing.assert_allclose(
            puw.get_value(actual_site.direction, to_unit="dimensionless"),
            puw.get_value(expected_site.direction, to_unit="dimensionless"),
        )
        for attr in ("center", "radius"):
            np.testing.assert_allclose(
                puw.get_value(getattr(actual_site, attr), to_unit="pm"),
                puw.get_value(getattr(expected_site, attr), to_unit="pm"),
            )
        assert actual_site.features == expected_site.features
        assert actual_site.metadata == expected_site.metadata

        identifier = start(direction)
        if loaded:
            view.player.go_to_structure(1)
            _confirm_placement(view, identifier, structure_index=0)
        else:
            placement.cancel(identifier)
            confirm(identifier)
        assert commits == [created]
        assert list(ph._models) == [original, created, expected]


def test_studio_reads_confirmed_snapshot_and_writer_can_resume(prepared_run):
    from tests.test_public_prepared_runs import create, reopen

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    view = molsysviewer.View()
    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    sent = []
    widget.send = sent.append
    widget.on_mount(view)
    with create(prepared_run) as writer:
        results = writer.resume(iter(prepared_run["entries"]))
        next(results)
        results.close()
    snapshot = view.addons.pharmacophoremt.screening.inspect_saved(prepared_run["path"])
    assert snapshot["progress"]["counts"]["pending_work"] == 1
    assert sent[-1]["runs"][0]["score_method"] == "checked_pose_coverage@1"
    widget.handle_action(view, "inspect_saved", {"run_id": sent[-1]["runs"][0]["id"]})
    assert "1 of 2 confirmed" in sent[-1]["progress"]
    assert "1 pending" in sent[-1]["progress"]
    with reopen(prepared_run) as writer:
        assert len(list(writer.resume(iter(prepared_run["entries"])))) == 1
    widget.on_unmount(view)


def test_addon_compares_attached_runs_through_the_native_api(paired):
    from pharmacophoremt.validation import compare_screening_runs
    from pharmacophoremt_results import ScreeningRunError, ScreeningRunView

    arms = (paired.left, paired.right)
    original = tuple(run.path.read_bytes() for run in arms)
    fields = [
        dict(input_mapping=run.input_mapping, unscored=run.unscored) for run in arms
    ]
    with ExitStack() as stack:
        native = [
            dict(
                arm,
                run_view=stack.enter_context(ScreeningRunView.open(run.path)),
                score_method="seeded_hit",
            )
            for run, arm in zip(arms, fields, strict=True)
        ]
        expected = compare_screening_runs(paired.cohort, *native, ef_fractions=(0.5,))

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        screening = view.addons.pharmacophoremt.screening
        attachments = [
            screening.inspect_saved(run.path)["attachment_id"] for run in arms
        ]
        descriptors = [
            dict(arm, attachment_id=key, score_method="seeded_hit")
            for key, arm in zip(attachments, fields, strict=True)
        ]
        assert (
            screening.compare_saved(paired.cohort, *descriptors, ef_fractions=(0.5,))
            == expected
        )
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        sent = []
        widget.send = sent.append
        widget.on_mount(view)
        document = dict(
            cohort=paired.cohort,
            baseline=fields[0],
            comparison=fields[1],
            ef_fractions=[0.5],
        )
        request = dict(
            baseline_id=attachments[0],
            comparison_id=attachments[1],
            score_method="seeded_hit",
            saved_comparison_request=1,
        )
        widget.handle_action(
            view, "compare_saved", dict(request, cohort_text=json.dumps(document))
        )
        table = sent[-1]["saved_comparison"]
        assert table["paired"] == 2
        assert ("Scored", 2, 3) in table["coverage"]
        assert ("Pending", 2, 1) in table["coverage"]
        assert ("Failed", 1, 1) in table["coverage"]
        assert ("Unavailable upstream", 1, 1) in table["coverage"]
        assert ("AUC", "1", "0", "-1") in table["metrics"]
        recipe = json.loads(sent[-1]["saved_comparison_recipe"])
        samples = sent[-1]["saved_comparison_samples"]
        assert [row["input_index"] for row in samples["rows"]] == [
            str(row["input_index"]) for row in paired.cohort
        ]
        rows = {row["input_index"]: row for row in samples["rows"]}
        assert rows["30"]["baseline"] == {"status": "Matched", "score": 1}
        assert rows["30"]["comparison"] == {"status": "Not matched", "score": 0}
        assert rows["101"]["baseline"] == {
            "status": "Unavailable upstream",
            "score": None,
        }
        assert rows["101"]["comparison"] == {"status": "Failed", "score": None}

        def select(arm, index, **extra):
            widget.handle_action(
                view,
                "inspect_compared_work",
                {
                    "compared_token": samples["token"],
                    "arm": arm,
                    "input_index": index,
                    **extra,
                },
            )
            return sent[-1]["compared_work_detail"]

        assert " · alpha" in select("baseline", "30")
        right = select("comparison", "30", work_key="alpha", run_id=attachments[0])
        assert " · v" in right and "Score 0 · seeded_hit@1" in right
        assert "This evaluation does not identify one source structure" in right
        assert "pending" in select("baseline", "12")
        assert "Unavailable upstream · acquisition · unavailable" in select(
            "baseline", "101"
        )
        assert "failed" in select("comparison", "101")
        assert "Choose an original input" in select("baseline", "999")
        assert recipe["options"]["cohort"] == paired.cohort
        assert (
            recipe["options"]["comparison"]["input_mapping"]
            == fields[1]["input_mapping"]
        )
        assert not any(key in json.dumps(recipe) for key in attachments)
        widget.handle_action(
            view,
            "replay_recipe",
            {
                "text": json.dumps(recipe),
                "replay_request": 6,
                "paths": {
                    "baseline": str(paired.left.path),
                    "comparison": str(paired.right.path),
                },
            },
        )
        assert sent[-1]["replay_result"]["comparison"] == table
        replayed_samples = sent[-1]["replay_result"]["comparison_samples"]
        assert replayed_samples["rows"] == samples["rows"]
        assert replayed_samples["token"] != samples["token"]
        widget.handle_action(
            view,
            "inspect_compared_work",
            {
                "compared_token": replayed_samples["token"],
                "arm": "comparison",
                "input_index": "30",
            },
        )
        detail = sent[-1]["compared_work_detail"]
        assert "Comparison · input 30" in detail
        assert " · v" in detail and "Score 0 · seeded_hit@1" in detail
        assert " · alpha" in select("baseline", "30")
        with molsysviewer.View() as receiver:
            ph = receiver.addons.pharmacophoremt
            locations = {"baseline": paired.left.path, "comparison": paired.right.path}
            replayed = ph.recipes.replay(json.dumps(recipe), paths=locations)
            assert replayed["status"] == "replayed" and replayed["result"] == expected
            assert "saved_sources" not in replayed
            assert not ph._saved_runs
            swapped = ph.recipes.replay(
                recipe, paths={**locations, "comparison": paired.left.path}
            )
            assert swapped["status"] == "unresolved" and swapped["result"] is None
            assert {row["role"]: row["status"] for row in swapped["assets"]} == {
                "baseline": "verified",
                "comparison": "changed",
            }

        document["comparison"] = {"input_mapping": fields[1]["input_mapping"][:-1]}
        widget.handle_action(
            view, "compare_saved", dict(request, cohort_text=json.dumps(document))
        )
        assert "map every declared work item" in sent[-1]["saved_comparison_error"]
        assert "saved_comparison" not in sent[-1]
        assert "current comparison" in select("baseline", "30")
        with paired.right.reopen():
            with pytest.raises(ScreeningRunError, match="locked"):
                screening.compare_saved(paired.cohort, *descriptors)
        widget.on_unmount(view)
    assert tuple(run.path.read_bytes() for run in arms) == original


def test_replayed_comparison_reads_only_the_verified_relocated_run(
    paired, tmp_path, monkeypatch
):
    import sqlite3
    from contextlib import closing

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as author, molsysviewer.View() as view:
        ph = author.addons.pharmacophoremt
        arms = [
            {
                "attachment_id": ph.screening.inspect_saved(run.path)["attachment_id"],
                "score_method": "seeded_hit",
                "input_mapping": run.input_mapping,
                "unscored": run.unscored,
            }
            for run in (paired.left, paired.right)
        ]
        recipe, _ = ph.recipes.capture_comparison(paired.cohort, *arms)
        relocated = tmp_path / "relocated.sqlite3"
        original = paired.right.path.read_bytes()
        relocated.write_bytes(original)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        payload = {
            "text": json.dumps(recipe),
            "base_dir": str(tmp_path),
            "paths": {"baseline": str(paired.left.path), "comparison": relocated.name},
        }
        with monkeypatch.context() as patch:
            patch.chdir(tmp_path)
            widget.handle_action(view, "replay_recipe", payload)
        payload["paths"]["comparison"] = str(relocated)
        samples = replies[-1]["replay_result"]["comparison_samples"]
        selection = {
            "compared_token": samples["token"],
            "input_index": "30",
            "arm": "comparison",
        }
        widget.handle_action(view, "inspect_compared_work", selection)
        assert "Score 0 · seeded_hit@1" in replies[-1]["compared_work_detail"]
        assert not view.addons.pharmacophoremt._saved_runs
        with closing(sqlite3.connect(relocated)) as connection:
            connection.execute("VACUUM")
        assert relocated.read_bytes() != original
        widget.handle_action(view, "inspect_compared_work", selection)
        assert "differs from the recipe" in replies[-1]["compared_work_detail"]
        widget.handle_action(
            view, "inspect_compared_work", {**selection, "arm": "baseline"}
        )
        assert "Score 1 · seeded_hit@1" in replies[-1]["compared_work_detail"]
        widget.handle_action(view, "replay_recipe", payload)
        assert "comparison_samples" not in replies[-1]["replay_result"]
        widget.handle_action(view, "inspect_compared_work", selection)
        assert "current comparison" in replies[-1]["compared_work_detail"]


def test_compared_sample_read_requires_the_captured_run_bytes(paired, tmp_path):
    import sqlite3
    from contextlib import closing

    original = paired.right.path.read_bytes()
    revised = tmp_path / "comparison.sqlite3"
    revised.write_bytes(original)
    large_index = 2**60 + 3

    def reindex(records):
        return [
            dict(
                row,
                input_index=large_index
                if row["input_index"] == 30
                else row["input_index"],
            )
            for row in records
        ]

    document = {
        "cohort": reindex(paired.cohort),
        "baseline": {
            "input_mapping": reindex(paired.left.input_mapping),
            "unscored": paired.left.unscored,
        },
        "comparison": {
            "input_mapping": reindex(paired.right.input_mapping),
            "unscored": paired.right.unscored,
        },
    }
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        screening = view.addons.pharmacophoremt.screening
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        widget.handle_action(
            view,
            "compare_saved",
            {
                "baseline_id": screening.inspect_saved(paired.left.path)[
                    "attachment_id"
                ],
                "comparison_id": screening.inspect_saved(revised)["attachment_id"],
                "score_method": "seeded_hit",
                "cohort_text": json.dumps(document),
            },
        )
        samples = replies[-1]["saved_comparison_samples"]
        assert str(large_index) in {row["input_index"] for row in samples["rows"]}
        recipe = json.loads(replies[-1]["saved_comparison_recipe"])
        assert large_index in {
            row["input_index"] for row in recipe["options"]["cohort"]
        }
        selection = {
            "compared_token": samples["token"],
            "input_index": str(large_index),
        }
        with closing(sqlite3.connect(revised)) as connection:
            connection.execute("VACUUM")
        assert revised.read_bytes() != original
        widget.handle_action(
            view, "inspect_compared_work", {**selection, "arm": "comparison"}
        )
        assert "saved run changed" in replies[-1]["compared_work_detail"]
        widget.handle_action(
            view, "inspect_compared_work", {**selection, "arm": "baseline"}
        )
        assert f"Baseline · input {large_index}" in replies[-1]["compared_work_detail"]
        assert " · alpha" in replies[-1]["compared_work_detail"]


def test_addon_validation_runs_native_retrospective_and_leave_one_out(monkeypatch):
    import molsysmt as msm

    from pharmacophoremt import io, validation
    from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError
    from pharmacophoremt.screening import PoseEvaluator
    from pharmacophoremt.validation import RetrospectiveValidator
    from pharmacophoremt_results import canonical_json
    from phmt_test_support.absence_inputs import system

    placed = np.array([[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]])
    source = system(
        "CCC.CCC.CCC.CCC", np.concatenate([placed] * 3 + [placed + [2, 0, 0]])
    )
    source.structures.append(coordinates=msm.get(source, coordinates=True))
    selections = [
        f"atom_index >= {index} and atom_index < {index + 3}" for index in (0, 3, 6, 9)
    ]
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with msm.view(source, viewer="MolSysViewer") as view:
        ph = view.addons.pharmacophoremt
        query = ph.modeler.from_ligand(
            source,
            selection=selections[0],
            features=["hydrophobicity"],
            radius="0.08 nm",
        )
        query_id = ph.models.add(query)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        sent = []
        widget.send = sent.append
        widget.on_mount(view)
        values = dict(
            kind="retrospective",
            model_id=query_id,
            actives=selections[:3],
            decoys=selections[3:],
            validation_request=1,
        )
        widget.handle_action(view, "review_validation", values)
        assert "3 active · 1 decoy" in sent[-1]["validation_plan"]
        token = sent[-1]["validation_review"]
        widget.handle_action(
            view, "run_validation", dict(values, validation_review=token, model_id=None)
        )
        assert "currently selected query" in sent[-1]["validation_plan"]
        widget.handle_action(view, "review_validation", values)
        widget.handle_action(
            view,
            "run_validation",
            dict(values, validation_review=sent[-1]["validation_review"]),
        )
        assert "4 of 4 evaluated · 0 failed" in sent[-1]["validation_report"]
        assert "Decoy 1 · not_matched · score 0" in sent[-1]["validation_report"]
        first_result = sent[-1]["retrospective_evidence"]
        assert [row["score"] for row in first_result["rows"]] == [1, 1, 1, 0]

        actual = ph.validation.last_panel_report()
        prepared = ph.validation.capture_ligands(
            actual["ligand_atom_indices"], structure_index=0
        )
        direct = RetrospectiveValidator(query, evaluator=PoseEvaluator(query)).run(
            prepared[:3], prepared[3:]
        )
        np.testing.assert_array_equal(actual["report"]["scores"], direct["scores"])
        assert actual["report"]["AUC"] == direct["AUC"] == 1.0

        evaluate = PoseEvaluator.evaluate

        def fail_one(self, molecular_system, *, pose_id, **options):
            if pose_id == 1:
                raise PoseEvaluationError(
                    pose_id=pose_id,
                    stage="recognition",
                    reason="fixture recognition failure",
                )
            return evaluate(self, molecular_system, pose_id=pose_id, **options)

        with monkeypatch.context() as patch:
            patch.setattr(PoseEvaluator, "evaluate", fail_one)
            widget.handle_action(view, "review_validation", values)
            widget.handle_action(
                view,
                "run_validation",
                dict(values, validation_review=sent[-1]["validation_review"]),
            )
        latest = sent[-1]["retrospective_evidence"]
        assert latest["token"] != first_result["token"]
        assert latest["counts"] == {"active": 2, "decoy": 1, "unscored": 1}
        assert [row["input_index"] for row in latest["rows"]] == [0, 1, 2, 3]
        assert [row["score"] for row in latest["rows"]] == [1.0, None, 1.0, 0.0]
        assert "fixture recognition failure" in latest["rows"][1]["diagnostic"]
        assert ph.validation.inspect_last_retrospective_ligand(1)["inspection"] is None
        decoy = ph.validation.inspect_last_retrospective_ligand(np.int64(3))
        assert decoy["label"] == "Decoy 1" and decoy["score"] == 0
        assert decoy["ligand_atom_indices"] == [9, 10, 11]
        assert decoy["evaluation"]["input_index"] == 3
        assert decoy["inspection"]["report"]["structure_index"] == 0
        assert decoy["inspection"]["fitted"] is None
        coords = msm.get(decoy["inspection"]["original"], coordinates=True)
        np.testing.assert_allclose(
            puw.get_value(coords, to_unit="nm"), [placed + [2, 0, 0]]
        )
        decoy["inspection"]["query"].name = "changed copy"
        assert (
            ph.validation.inspect_last_retrospective_ligand(3)["inspection"][
                "query"
            ].name
            != "changed copy"
        )
        plots = getattr(view.addons.manager, "result_plots", None)
        if plots is None:
            with pytest.raises(RuntimeError, match="no floating result plots"):
                ph.validation.plot_last_retrospective_scores()
        else:
            view.addons.enable("pharmacophoremt")
            state = {"retrospective_plot_request": 1, "threshold": 1.0}
            widget.handle_action(
                view,
                "plot_retrospective_scores",
                {**state, "retrospective_token": first_result["token"]},
            )
            assert (
                "latest retrospective cohort" in sent[-1]["retrospective_plot_status"]
            )
            widget.handle_action(
                view,
                "plot_retrospective_scores",
                {**state, "retrospective_token": latest["token"]},
            )
            assert "Scores opened" in sent[-1]["retrospective_plot_status"]
            (strict_chart,) = plots._message()["cards"]
            assert [point["key"] for point in strict_chart["points"]] == ["0", "2"]
            for invalid in (True, np.nan, -0.1, 1.1, "0.5"):
                with pytest.raises(ValueError, match="threshold from 0 to 1"):
                    ph.validation.plot_last_retrospective_scores(threshold=invalid)
            assert plots._message()["cards"] == [strict_chart]
            card_id = ph.validation.plot_last_retrospective_scores(threshold=0)
            (all_scores,) = plots._message()["cards"]
            assert card_id != strict_chart["id"]
            assert [
                (point["key"], point["value"]) for point in all_scores["points"]
            ] == [("0", 1.0), ("2", 1.0), ("3", 0.0)]
        widget.handle_action(
            view, "export_validation_evidence", {"validation_file_request": 1}
        )
        retrospective_json = sent[-1]["validation_evidence_json"]
        detached_report = validation.from_evidence_json(retrospective_json)
        assert detached_report["report"]["query_identity"] == direct["query_identity"]
        legacy_report = dict(detached_report["report"])
        legacy_report.pop("query_identity")
        legacy_json = validation.as_evidence_json(
            {**detached_report, "report": legacy_report}
        )
        legacy = validation.from_evidence_json(legacy_json)
        assert "query_identity" not in legacy["report"]
        np.testing.assert_array_equal(
            legacy["report"]["scores"], legacy_report["scores"]
        )
        assert detached_report["ligand_atom_indices"] == [
            [0, 1, 2],
            [3, 4, 5],
            [6, 7, 8],
            [9, 10, 11],
        ]
        assert (
            detached_report["report"]["failures"]
            == ph.validation.last_panel_report()["report"]["failures"]
        )
        np.testing.assert_array_equal(detached_report["report"]["scores"], [1, 1, 0])
        assert json.loads(io.as_json(detached_report["query"])) == json.loads(
            io.as_json(ph.models.get(query_id))
        )

        tampered = json.loads(retrospective_json)
        tampered["body"]["structure_index"] = 1
        with pytest.raises(ValueError, match="recorded identity"):
            validation.from_evidence_json(json.dumps(tampered))
        tampered["body"]["prepared"][0]["sha256"] = "0" * 64
        tampered["sha256"] = sha256(
            canonical_json(tampered["body"]).encode()
        ).hexdigest()
        with pytest.raises(ValueError, match="Prepared ligand bytes"):
            validation.from_evidence_json(json.dumps(tampered))

        def fail_decoy(self, molecular_system, *, pose_id, **options):
            if pose_id == 3:
                raise PoseEvaluationError(
                    pose_id=pose_id, stage="recognition", reason="fixture decoy failure"
                )
            return evaluate(self, molecular_system, pose_id=pose_id, **options)

        with monkeypatch.context() as patch:
            patch.setattr(PoseEvaluator, "evaluate", fail_decoy)
            single_class = RetrospectiveValidator(
                query, evaluator=PoseEvaluator(query)
            ).run(prepared[:3], prepared[3:], on_error="record")
        wire = validation.as_evidence_json({**detached_report, "report": single_class})
        assert json.loads(wire)["body"]["report"]["AUC"] is None
        restored_metrics = validation.from_evidence_json(wire)["report"]
        assert np.isnan(restored_metrics["AUC"]) and np.isnan(
            restored_metrics["BEDROC"]
        )

        def select(index, token=latest["token"]):
            widget.handle_action(
                view,
                "select_retrospective_ligand",
                {
                    "input_index": index,
                    "retrospective_token": token,
                },
            )
            return sent[-1]["retrospective_status"]

        assert "latest retrospective cohort" in select(3, first_result["token"])
        assert "Choose an input index" in select(True)
        assert select(3) == "Selected 3 ligand atoms."
        assert view.active_selection.atom_indices == [9, 10, 11]
        indices = ph.validation.last_panel_report()["report"]["evaluated_indices"]
        assert ph.validation.select_last_retrospective_ligand(indices[0]) == [0, 1, 2]
        assert ph.validation.select_last_retrospective_ligand(1) == [3, 4, 5]
        view.set_structure(1)
        assert "Return to the evaluated" in select(3)
        assert view.active_selection.atom_indices == [3, 4, 5]
        view.set_structure(0)
        widget.on_unmount(view)
        widget.on_mount(view)
        widget.handle_action(view, "refresh_pharmacophore", {})
        assert sent[-1]["retrospective_evidence"] == latest

        loo = dict(
            values,
            kind="loo",
            decoys=[],
            aligned_frame=True,
            min_sites=1,
            validation_request=2,
        )
        widget.handle_action(view, "review_validation", loo)
        widget.handle_action(
            view,
            "run_validation",
            dict(loo, validation_review=sent[-1]["validation_review"]),
        )
        assert "3 of 3 retrieved · recall 1" in sent[-1]["validation_report"]
        assert sent[-1]["retrospective_evidence"] is None
        cohort = sent[-1]["loo_evidence"]
        assert [row["id"] for row in cohort["rounds"]] == ["0", "1", "2"]
        assert [row["fit"] for row in cohort["rounds"]] == [1.0, 1.0, 1.0]
        if plots is None:
            with pytest.raises(RuntimeError, match="no floating result plots"):
                ph.validation.plot_last_leave_one_out_rounds()
        else:
            assert plots._message()["cards"] == []
            widget.handle_action(
                view,
                "plot_loo_rounds",
                {"loo_run_token": cohort["token"], "loo_plot_request": 1},
            )
            assert "Round fits opened" in sent[-1]["loo_plot_status"]
            (first_card,) = plots._message()["cards"]
            assert [
                (point["key"], point["value"]) for point in first_card["points"]
            ] == [("0", 1.0), ("1", 1.0), ("2", 1.0)]
        with pytest.raises(ValueError, match="Run retrospective validation"):
            ph.validation.select_last_retrospective_ligand(1)
        record = ph.validation.last_panel_report()
        assert [row["held_out_idx"] for row in record["report"]["rounds"]] == [0, 1, 2]
        record["report"]["rounds"][0]["pharmacophore"].name = "changed copy"
        assert (
            ph.validation.last_panel_report()["report"]["rounds"][0][
                "pharmacophore"
            ].name
            != "changed copy"
        )
        models_before = set(ph._models)
        native = ph.validation.inspect_last_leave_one_out_round(np.int64(1))
        assert native["training_indices"] == [0, 2]
        assert native["held_out_atom_indices"] == [3, 4, 5]
        assert (
            native["round"]["evaluation"] == record["report"]["rounds"][1]["evaluation"]
        )
        assert native["inspection"]["query"].n_interaction_sites > 0
        assert native["inspection"]["fitted"] is None
        loo_json = ph.validation.export_panel_evidence()
        with molsysviewer.View() as receiver:
            receiving = receiver.addons.pharmacophoremt
            open_widget = receiver.addons.resolve_panel_widget(
                "pharmacophoremt", "pharmacophore"
            )
            replies = []
            open_widget.send = replies.append
            open_widget.on_mount(receiver)
            open_widget.handle_action(
                receiver,
                "open_validation_evidence",
                {"text": retrospective_json, "validation_file_request": 2},
            )
            assert (
                replies[-1]["validation_file_status"]
                == "Opened detached validation evidence."
            )
            assert replies[-1]["retrospective_evidence"]["source_bound"] is False
            assert replies[-1]["retrospective_evidence"]["rows"] == latest["rows"]
            open_widget.handle_action(
                receiver,
                "open_validation_evidence",
                {"text": loo_json, "validation_file_request": 3},
            )
            assert replies[-1]["loo_evidence"]["source_bound"] is False
            assert receiving.validation.export_panel_evidence() == loo_json
            portable = receiving.validation.inspect_last_leave_one_out_round(1)
            assert portable["round"]["evaluation"] == native["round"]["evaluation"]
            assert portable["held_out_atom_indices"] == [3, 4, 5]
            assert json.loads(
                io.as_json(portable["inspection"]["query"])
            ) == json.loads(io.as_json(native["inspection"]["query"]))
            np.testing.assert_allclose(
                puw.get_value(
                    msm.get(portable["inspection"]["original"], coordinates=True),
                    to_unit="nm",
                ),
                [placed],
            )
            assert receiver.molsys is None and not receiving._models
            with pytest.raises(ValueError, match="evaluated source view"):
                receiving.validation.select_last_leave_one_out_ligand(1)
            open_widget.handle_action(
                receiver,
                "open_validation_evidence",
                {"text": json.dumps(tampered), "validation_file_request": 4},
            )
            assert "recorded identity" in replies[-1]["validation_file_status"]
            assert receiving.validation.export_panel_evidence() == loo_json
            open_widget.on_unmount(receiver)
        native["round"]["pharmacophore"].name = "independent round copy"
        assert (
            ph.validation.inspect_last_leave_one_out_round(1)["round"][
                "pharmacophore"
            ].name
            != "independent round copy"
        )

        target = {
            "loo_run_token": cohort["token"],
            "input_index": 1,
            "loo_round_request": 4,
        }

        def round_action(action, **overrides):
            widget.handle_action(view, action, {**target, **overrides})
            return sent[-1]

        first = round_action("inspect_loo_round")
        assert "Training ligands 1, 3" in first["loo_round_detail"]
        assert first["loo_page"]["counts"]["assignments"] > 0
        assert first["loo_pose_views"]["poses"] == ["original"]
        assert (
            round_action("select_loo_ligand")["loo_view_status"]
            == "Selected 3 held-out atoms."
        )
        view.set_structure(1)
        assert (
            "Return to the evaluated"
            in round_action("select_loo_ligand")["loo_view_status"]
        )
        assert view.active_selection.atom_indices == [3, 4, 5]
        assert ph.validation.inspect_last_leave_one_out_round(1)["structure_index"] == 0
        page = {
            "placed_token": first["loo_page"]["token"],
            "placed_request": 1,
            "group": "clashes",
            "offset": 0,
        }
        assert round_action("page_loo_evidence", **page)["loo_page"]["rows"] == []
        handle = round_action("prepare_loo_pose", pose="original")["loo_pose_views"][
            "handles"
        ]["original"]
        host = view.addons.manager.presentations
        child = host.get(handle)
        assert (
            len(child.shapes.tags())
            == native["inspection"]["query"].n_interaction_sites
        )
        np.testing.assert_allclose(
            puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm"),
            [placed],
        )
        assert set(ph._models) == models_before
        round_action("inspect_loo_round", input_index=2)
        assert host.records() == []
        assert (
            "latest leave-one-out"
            in round_action("page_loo_evidence", **page)["loo_status"]
        )
        assert (
            "Inspect the selected"
            in round_action("prepare_loo_pose", pose="original")["loo_view_status"]
        )
        view.set_structure(0)

        empty = dict(loo, min_sites=8, validation_request=3)
        widget.handle_action(view, "review_validation", empty)
        widget.handle_action(
            view,
            "run_validation",
            dict(empty, validation_review=sent[-1]["validation_review"]),
        )
        assert "0 of 3 retrieved" in sent[-1]["validation_report"]
        empty_token = sent[-1]["loo_evidence"]["token"]
        assert (
            "latest leave-one-out"
            in round_action("inspect_loo_round")["loo_view_status"]
        )
        no_hypothesis = round_action("inspect_loo_round", loo_run_token=empty_token)
        assert "No hypothesis" in no_hypothesis["loo_round_detail"]
        assert (
            no_hypothesis["loo_page"] is None
            and no_hypothesis["loo_pose_views"] is None
        )
        assert ph.validation.select_last_leave_one_out_ligand(1) == [3, 4, 5]
        empty_report = validation.from_evidence_json(
            ph.validation.export_panel_evidence()
        )["report"]
        assert all(row["pharmacophore"] is None for row in empty_report["rounds"])
        assert all(row["fit"] is None for row in sent[-1]["loo_evidence"]["rounds"])
        if plots is not None:
            assert plots._message()["cards"] == []
            with pytest.raises(ValueError, match="No leave-one-out round"):
                ph.validation.plot_last_leave_one_out_rounds()

            mixed = dict(
                loo,
                actives=[selections[0], selections[1], selections[3]],
                validation_request=4,
            )
            widget.handle_action(view, "review_validation", mixed)
            widget.handle_action(
                view,
                "run_validation",
                dict(mixed, validation_review=sent[-1]["validation_review"]),
            )
            assert [row["fit"] for row in sent[-1]["loo_evidence"]["rounds"]] == [
                None,
                None,
                0.0,
            ]
            card_id = ph.validation.plot_last_leave_one_out_rounds()
            (card,) = plots._message()["cards"]
            assert card["points"] == [
                {"key": "2", "label": "Held-out ligand 3", "value": 0.0}
            ]
            event = {
                "event": "result_plot_selected",
                "card_id": card_id,
                "key": "2",
                "request_id": "held-out-fit-zero",
            }
            view._handle_frontend_event(
                {**event, "card_id": first_card["id"], "key": "0"}
            )
            host = view.addons.manager.presentations
            assert not host.records()
            view._handle_frontend_event(event)
            (pose_record,) = host.records()
            assert pose_record["title"] == "Held-out ligand 3 · source structure 0"
            coords = msm.get(host.get(pose_record["id"]).molsys, coordinates=True)
            np.testing.assert_allclose(
                puw.get_value(coords, to_unit="nm"), [placed + [2, 0, 0]]
            )
            plots.close(card_id)
            assert not host.records()
        widget.on_unmount(view)


def test_addon_pages_saved_work_and_reads_original_item_evidence(saved):
    original = saved.path.read_bytes()
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        screening = view.addons.pharmacophoremt.screening
        handle = screening.inspect_saved(saved.path)["attachment_id"]
        first = screening.page_saved_work(handle, limit=2)
        assert [row["work_key"] for row in first["records"]] == ["alpha", "beta"]
        assert first["next_offset"] == 2
        second = screening.page_saved_work(handle, offset=first["next_offset"], limit=2)
        assert [row["work_key"] for row in second["records"]] == ["gamma", "delta"]
        assert second["next_offset"] == 4
        last = screening.page_saved_work(handle, offset=4, limit=2)
        assert [row["work_key"] for row in last["records"]] == ["epsilon"]
        assert last["next_offset"] is None
        selected = screening.page_saved_work(
            handle, status="not_matched", source_key="source:repeated"
        )
        assert [row["work_key"] for row in selected["records"]] == ["beta"]
        assert screening.page_saved_work(handle, source_key="missing")["records"] == []
        assert (
            screening.inspect_saved_work(handle, "beta")["outcome"]["ranking_score"]
            == 0
        )
        assert screening.inspect_saved_work(handle, "gamma")["status"] == "failed"
        pending = screening.inspect_saved_work(handle, "delta")
        assert pending["outcome"] is None and pending["attempts"]["staged"] == 1
        for work_key in ("delta", "gamma"):
            poses = screening.inspect_saved_poses(handle, work_key)
            assert poses["original"] is None and poses["fitted"] is None
            assert "no confirmed pose" in poses["pose_errors"]["original"]
        ranking = screening.rank_saved_work(handle, score_method="seeded_hit@1")
        assert [
            (row["outcome"]["work_key"], row["outcome"]["ranking_score"])
            for row in ranking["records"]
        ] == [("alpha", 1), ("beta", 0)]
        assert ranking["summary"]["counts"]["pending_work"] == 2
        assert ranking["summary"]["counts"]["failed_work"] == 1
        assert (
            screening.rank_saved_work(handle, score_method="seeded_hit@1", limit=0)[
                "records"
            ]
            == []
        )
        with pytest.raises(ValueError, match="score criterion"):
            screening.rank_saved_work(handle, score_method="checked_pose_coverage@1")
        with pytest.raises(ValueError, match="positive integer"):
            screening.page_saved_work(handle, limit=0)

        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        messages = []
        widget.send = messages.append
        widget.on_mount(view)
        payload = {"run_id": handle, "saved_work_request": 7}
        widget.handle_action(view, "page_saved_work", {**payload, "status": "pending"})
        assert messages[-1]["runs"][0]["score_method"] == "seeded_hit@1"
        assert messages[-1]["saved_work_request"] == 7
        assert [
            row["work_key"] for row in messages[-1]["saved_work_page"]["records"]
        ] == ["delta", "epsilon"]
        assert messages[-1]["saved_work_recipe"]["options"] == {
            "offset": 0,
            "limit": 20,
            "status": "pending",
            "source_key": None,
        }
        widget.handle_action(
            view, "rank_saved_work", {**payload, "score_method": "seeded_hit@1"}
        )
        ranked = messages[-1]["saved_work_ranking"]
        assert [
            (row["work_key"], row["ranking_score"]) for row in ranked["records"]
        ] == [("alpha", 1), ("beta", 0)]
        from_chart = {**payload, "ranking_token": ranked["token"]}
        widget.handle_action(
            view, "inspect_ranked_work", {**from_chart, "work_key": "gamma"}
        )
        assert "current score chart" in messages[-1]["saved_work_detail"]
        widget.handle_action(
            view, "inspect_ranked_work", {**from_chart, "work_key": "beta"}
        )
        assert "Score 0 · seeded_hit@1" in messages[-1]["saved_work_detail"]
        assert "occurrence " in messages[-1]["saved_work_detail"]
        assert "Original pose unavailable" in messages[-1]["saved_work_detail"]
        assert "saved_pose_views" not in messages[-1]
        assert messages[-1]["saved_work_recipe"]["operation"] == "inspect"
        assert messages[-1]["saved_work_recipe"]["options"] == {"work_key": "beta"}
        widget.handle_action(
            view, "inspect_saved_work", {**payload, "work_key": "gamma"}
        )
        assert "failed" in messages[-1]["saved_work_detail"]
        assert "Unscored" in messages[-1]["saved_work_detail"]
        widget.handle_action(
            view, "inspect_saved_work", {**payload, "work_key": "delta"}
        )
        assert "pending" in messages[-1]["saved_work_detail"]
        assert "Score" not in messages[-1]["saved_work_detail"]
        widget.on_unmount(view)
    assert saved.path.read_bytes() == original


def test_ranked_chart_refuses_a_changed_saved_run_until_ranked_again(saved, tmp_path):
    import sqlite3
    from contextlib import closing

    copied = tmp_path / "ranked.sqlite3"
    original = saved.path.read_bytes()
    copied.write_bytes(original)
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        screening = view.addons.pharmacophoremt.screening
        handle = screening.inspect_saved(copied)["attachment_id"]
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        common = {"run_id": handle, "score_method": "seeded_hit@1"}
        widget.handle_action(view, "rank_saved_work", common)
        previous = replies[-1]["saved_work_ranking"]["token"]

        with closing(sqlite3.connect(copied)) as connection:
            connection.execute("VACUUM")
        assert copied.read_bytes() != original
        assert screening.inspect_saved_work(handle, "alpha")["status"] == "matched"

        selection = {**common, "work_key": "alpha", "ranking_token": previous}
        widget.handle_action(view, "inspect_ranked_work", selection)
        assert "saved run changed" in replies[-1]["saved_work_detail"]

        widget.handle_action(view, "rank_saved_work", common)
        current = replies[-1]["saved_work_ranking"]["token"]
        assert current != previous
        widget.handle_action(view, "inspect_ranked_work", selection)
        assert "current score chart" in replies[-1]["saved_work_detail"]
        widget.handle_action(
            view, "inspect_ranked_work", {**selection, "ranking_token": current}
        )
        assert "Score 1 · seeded_hit@1" in replies[-1]["saved_work_detail"]
        widget.handle_action(view, "page_saved_work", common)
        widget.handle_action(
            view, "inspect_ranked_work", {**selection, "ranking_token": current}
        )
        assert "current score chart" in replies[-1]["saved_work_detail"]


def test_floating_saved_ranking_keeps_scalar_evidence_and_verifies_run(
    saved, tmp_path, monkeypatch
):
    import sqlite3
    from contextlib import closing
    from hashlib import sha256

    path = tmp_path / "ranking.sqlite3"
    path.write_bytes(saved.path.read_bytes())
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        view.addons.enable("pharmacophoremt")
        plot = view.addons.pharmacophoremt.screening.plot_saved_work
        options = {"score_method": "seeded_hit@1", "pose": "fitted"}
        screen = view.addons.pharmacophoremt.screening
        attachment = screen.inspect_saved(path)["attachment_id"]
        if not hasattr(view.addons.manager, "result_plots"):
            with pytest.raises(RuntimeError, match="no floating result plots"):
                plot(attachment, **options)
            return

        feedback = []

        def record_feedback(message):
            if message["op"] == "result_plot_feedback":
                feedback.append(message["message"])

        monkeypatch.setattr(view, "_send_runtime_only", record_feedback)

        def select(card):
            view._handle_frontend_event(
                {
                    "event": "result_plot_selected",
                    "card_id": card,
                    "key": sha256(b"beta").hexdigest(),
                    "request_id": "result-activation",
                }
            )

        with pytest.raises(ValueError, match="between 1 and 128"):
            plot(attachment, limit=129, **options)
        with pytest.raises(ValueError, match="original or fitted"):
            plot(attachment, score_method="seeded_hit@1", pose="other")
        previous = plot(attachment, **options)
        select(previous)
        assert (
            "Score 0 · seeded_hit@1 · Fitted pose unavailable · "
            "This evaluation does not identify one source structure and atom selection."
        ) in feedback[-1]
        assert not view.addons.manager.presentations.records()
        with closing(sqlite3.connect(path)) as connection:
            connection.execute("VACUUM")
        select(previous)
        assert "saved run changed" in feedback[-1]

        current = plot(attachment, **options)
        assert current != previous
        assert len(feedback) == 2
        select(previous)
        assert len(feedback) == 2
        select(current)
        assert len(feedback) == 3
        view.addons.manager.result_plots.close(current)
        select(current)
        assert len(feedback) == 3


def test_saved_recipe_replays_exact_bytes_and_resolves_relocated_assets(
    saved, tmp_path, monkeypatch
):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as source, molsysviewer.View() as receiver:
        ph = source.addons.pharmacophoremt
        target = receiver.addons.pharmacophoremt
        attachment = ph.screening.inspect_saved(saved.path)["attachment_id"]
        recipe, result = ph.recipes.capture_saved(
            attachment,
            "rank",
            options={"score_method": "seeded_hit@1", "limit": 2},
        )
        assert result == ph.screening.rank_saved_work(
            attachment, score_method="seeded_hit@1", limit=2
        )
        assert (
            recipe["runs"]["run"]["sha256"]
            == sha256(saved.path.read_bytes()).hexdigest()
        )
        new_dir = tmp_path / "receiving"
        new_dir.mkdir()
        manifest = new_dir / "work.json"
        manifest.write_text(json.dumps(recipe), encoding="utf-8")
        missing = target.recipes.replay_file(manifest)
        assert missing["assets"][0]["status"] == "missing"
        moved = new_dir / "relocated.sqlite3"
        original = saved.path.read_bytes()
        moved.write_bytes(original)
        paths = {"run": moved}
        exact = target.recipes.replay_file(manifest, paths=paths)
        assert exact["status"] == "replayed" and exact["result"] == result
        assert "saved_sources" not in exact
        assert not target._saved_runs
        widget = receiver.addons.resolve_panel_widget(
            "pharmacophoremt", "pharmacophore"
        )
        messages = []
        widget.send = messages.append
        widget.handle_action(
            receiver,
            "replay_recipe",
            {
                "text": json.dumps(recipe),
                "paths": {"run": str(moved)},
                "replay_request": 3,
            },
        )
        assert messages[-1]["replay_request"] == 3
        receipt = messages[-1]["replay_result"]
        assert "2 scored · 1 failed · 2 pending" in receipt["text"]
        assert [
            (row["work_key"], row["ranking_score"])
            for row in receipt["ranking"]["records"]
        ] == [("alpha", 1.0), ("beta", 0.0)]
        selection = {
            "replay_token": receipt["token"],
            "work_key": "beta",
            "replay_request": 3,
            "replay_rank_request": 2,
        }
        widget.handle_action(receiver, "inspect_replayed_ranked_work", selection)
        assert messages[-1]["replay_rank_request"] == 2
        assert "Score 0 · seeded_hit@1" in messages[-1]["replay_rank_detail"]
        selected_recipe = messages[-1]["replay_rank_recipe"]
        assert selected_recipe["operation"] == "inspect"
        evidence = target.recipes.replay(selected_recipe, base_dir=new_dir)["result"]
        assert evidence["outcome"]["work_key"] == "beta"
        assert not target._saved_runs
        widget.handle_action(
            receiver, "inspect_replayed_ranked_work", {**selection, "work_key": "gamma"}
        )
        assert "current replayed score chart" in messages[-1]["replay_rank_detail"]
        plots = getattr(receiver.addons.manager, "result_plots", None)
        assert receipt["can_plot_ranking"] is (plots is not None)
        if plots is not None:
            receiver.addons.enable("pharmacophoremt")
            feedback = []

            def record_feedback(message):
                if message["op"] == "result_plot_feedback":
                    feedback.append(message["message"])

            monkeypatch.setattr(receiver, "_send_runtime_only", record_feedback)
            with pytest.raises(ValueError, match="saved ranking recipe"):
                target.recipes.plot_saved_ranking(selected_recipe)
            too_many = {**recipe, "options": {**recipe["options"], "limit": 129}}
            with pytest.raises(ValueError, match="between 1 and 128"):
                target.recipes.plot_saved_ranking(too_many)
            python_card = target.recipes.plot_saved_ranking(
                manifest.read_text(), base_dir=new_dir, paths=paths
            )
            assert not target._saved_runs
            widget.handle_action(
                receiver, "plot_replayed_ranking", {**selection, "pose": "original"}
            )
            assert "Score chart opened" in messages[-1]["replay_rank_plot_status"]
            (card,) = plots._message()["cards"]
            assert card["id"] != python_card
            assert [point["value"] for point in card["points"]] == [1.0, 0.0]
            event = {
                "event": "result_plot_selected",
                "card_id": card["id"],
                "key": card["points"][1]["key"],
                "request_id": "replayed-result",
            }
            receiver._handle_frontend_event(event)
            assert "Score 0 · seeded_hit@1" in feedback[-1]
            assert "Original pose unavailable" in feedback[-1]

        moved.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
        widget.handle_action(receiver, "inspect_replayed_ranked_work", selection)
        assert "SHA-256 differs from the recipe" in messages[-1]["replay_rank_detail"]
        assert "replay_rank_recipe" not in messages[-1]
        updated = target.recipes.replay_file(manifest, paths=paths)
        assert updated["assets"][0]["status"] == "changed" and updated["result"] is None
        if plots is not None:
            receiver._handle_frontend_event(event)
            assert "SHA-256 differs from the recipe" in feedback[-1]
            with pytest.raises(ValueError, match="SHA-256 differs from the recipe"):
                target.recipes.plot_saved_ranking(recipe, base_dir=new_dir, paths=paths)
            widget.handle_action(
                receiver,
                "replay_recipe",
                {"text": json.dumps(recipe), "paths": {"run": str(moved)}},
            )
            assert "changed" in messages[-1]["replay_result"]["text"]
            assert plots._message()["cards"] == []
            receiver._handle_frontend_event(event)
            assert len(feedback) == 2
        assert saved.path.read_bytes() == original
        recipe["runs"]["run"]["file"] = "../outside.sqlite3"
        with pytest.raises(ValueError, match="file identity"):
            target.recipes.replay(recipe, base_dir=new_dir)


def test_source_recipe_publishes_only_a_successful_new_native_snapshot(tmp_path):
    import molsysmt as msm

    from tests.test_reference_ligand import benzene

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with (
        msm.view(benzene(), viewer="MolSysViewer") as view,
        molsysviewer.View() as receiver,
    ):
        ph = view.addons.pharmacophoremt
        path = tmp_path / "molecule.h5msm"
        options = dict(
            selection=list(range(6)), structure_index=0, chemical_state="reference"
        )
        recipe, original = ph.recipes.capture_source(
            path, "from_ligand", options=options
        )
        assert (
            path.is_file()
            and recipe["source"]["sha256"] == sha256(path.read_bytes()).hexdigest()
        )
        with pytest.raises(FileExistsError, match="new source"):
            ph.recipes.capture_source(path, "from_ligand", options=options)
        failed = tmp_path / "never-published.h5msm"
        with pytest.raises(Exception, match="frame|structure|index"):
            ph.recipes.capture_source(
                failed, "from_ligand", options={**options, "structure_index": 9}
            )
        assert not failed.exists()
        target = receiver.addons.pharmacophoremt
        replayed = target.recipes.replay(recipe, base_dir=tmp_path)
        assert replayed["status"] == "replayed"
        assert replayed["result"].n_interaction_sites == original.n_interaction_sites
        assert target._models == {}
        widget = receiver.addons.resolve_panel_widget(
            "pharmacophoremt", "pharmacophore"
        )
        messages = []
        widget.send = messages.append
        widget.handle_action(
            receiver,
            "replay_recipe",
            {"base_dir": str(tmp_path), "text": json.dumps(recipe)},
        )
        receipt = messages[-1]["replay_result"]
        assert not target._models
        for _ in range(2):
            widget.handle_action(
                receiver,
                "show_replayed_model",
                {"replay_token": receipt["token"], "result_index": 0},
            )
        assert len(target._models) == 1
        assert len(target._overlays) == 1


def test_project_reopens_exact_native_query_and_closed_result(tmp_path, prepared_run):
    from pharmacophoremt_results import ScreeningRunStore

    query = prepared_run["query_path"]
    run = prepared_run["path"]
    bindings = {
        "query_bytes": query.read_bytes(),
        "context": prepared_run["plan"].context,
        "manifest_path": prepared_run["manifest"],
    }
    work = prepared_run["mappings"][0]
    with ScreeningRunStore.create(run, run_id="project:original", **bindings) as writer:
        attempt = writer.begin(work["work_key"])
        writer.stage(
            attempt,
            dict(
                work,
                native_result={"pose_id": work["work_key"], "status": "not_matched"},
                ranking_score=0.0,
                score_method="checked_pose_coverage@1",
            ),
        )
        writer.publish(attempt)
    original_run = run.read_bytes()
    manifest = tmp_path / "project.json"
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as creating:
        ph = creating.addons.pharmacophoremt
        record = ph.project.save(manifest, query_path=query, run_path=run)
        assert record["query"]["sha256"] == sha256(bindings["query_bytes"]).hexdigest()
        assert record["run"]["sha256"] == sha256(original_run).hexdigest()
        with pytest.raises(FileExistsError):
            ph.project.save(manifest, query_path=query, run_path=run)
        other = tmp_path / "reformatted.json"
        other.write_bytes(bindings["query_bytes"] + b"\n")
        with pytest.raises(ValueError, match="different native query"):
            ph.project.save(
                tmp_path / "mismatched.json", query_path=other, run_path=run
            )
        assert not (tmp_path / "mismatched.json").exists()

    with molsysviewer.View() as reopened:
        reopened.load(prepared_run["source"])
        ph = reopened.addons.pharmacophoremt
        source = reopened.molsys
        reopened.shapes.add_sphere(
            center="[0, 0.8, 0] nm", radius="0.15 nm", tag="unrelated"
        )
        widget = reopened.addons.resolve_panel_widget(
            "pharmacophoremt", "pharmacophore"
        )
        messages = []
        widget.send = messages.append
        widget.on_mount(reopened)
        values = {"path": str(manifest)}
        limited = ph.project.open(manifest, max_query_bytes=1, max_run_bytes=1)
        assert [asset["status"] for asset in limited["assets"]] == [
            "unavailable",
            "unavailable",
        ]
        invalid = tmp_path / "invalid-project.json"
        invalid.write_text(
            json.dumps(
                {**record, "query": {**record["query"], "file": "../query.json"}}
            )
        )
        with pytest.raises(ValueError, match="Invalid project query file identity"):
            ph.project.open(invalid)

        new_query = query.rename(tmp_path / "moved-query.json")
        run.write_bytes(b"!" + original_run[1:])
        widget.handle_action(reopened, "open_project", values)
        assert "missing" in messages[-1]["project_status"]
        assert "changed" in messages[-1]["project_status"]
        assert not messages[-1]["models"] and not messages[-1]["runs"]
        assert reopened.shapes.tags() == ["unrelated"]
        report = ph.project.last_report()
        assert [asset["status"] for asset in report["assets"]] == ["missing", "changed"]
        assert report["manifest"] == record

        moved_run = tmp_path / "moved-run.sqlite3"
        moved_run.write_bytes(original_run)
        options = {"query_path": str(new_query), "run_path": str(moved_run)}
        widget.handle_action(reopened, "open_project", dict(values, **options))
        assert "Reopened" in messages[-1]["project_status"]
        result = ph.project.last_report()
        model_id, run_id = result["model_id"], result["attachment_id"]
        assert messages[-1]["selected"] == model_id
        assert messages[-1]["selected_run"] == run_id
        assert (
            ph.models.export_json(model_id).encode("utf-8") == bindings["query_bytes"]
        )
        assert reopened.molsys is source
        tags = reopened.shapes.tags()
        assert "unrelated" in tags and len(tags) > 1
        assert ph.project.open(manifest, **options) == result
        assert reopened.shapes.tags() == tags
        widget.handle_action(reopened, "inspect_saved", {"run_id": run_id})
        assert "1 of 2 confirmed" in messages[-1]["progress"]
        assert "0 matched · 1 not matched" in messages[-1]["progress"]
        widget.on_unmount(reopened)

        other_id = ph.screening.inspect_saved(moved_run)["attachment_id"]
        assert other_id != run_id
        # Publishing or staging new work keeps the configuration, but changes
        # the project-bound evidence. Even a native-valid edit requires a new manifest.
        with ScreeningRunStore.open(moved_run, **bindings) as writer:
            writer.begin(prepared_run["mappings"][1]["work_key"])
        with pytest.raises(ValueError, match="differs from the project"):
            ph.screening.compare_saved(
                [], {"attachment_id": run_id}, {"attachment_id": other_id}
            )
        failed = ph.project.open(manifest, **options)
        assert failed["assets"][1]["status"] == "changed"
        assert "attachment_id" not in failed
        assert reopened.shapes.tags() == tags


def test_native_session_and_project_reopen_with_one_query_overlay(
    tmp_path, prepared_run
):
    import molsysmt as msm

    from pharmacophoremt_results import ScreeningRunStore

    query = prepared_run["query_path"]
    run = prepared_run["path"]
    with ScreeningRunStore.create(
        run,
        run_id="project:session",
        query_bytes=query.read_bytes(),
        context=prepared_run["plan"].context,
        manifest_path=prepared_run["manifest"],
    ):
        pass
    source = prepared_run["source"]
    xyz = msm.get(source, coordinates=True)
    shifted = puw.get_value(xyz, to_unit="nm") + [0.04, 0.0, 0.0]
    source.structures.append(coordinates=puw.quantity(shifted, "nm"))
    expected_coordinates = puw.get_value(
        msm.get(source, coordinates=True), to_unit="nm"
    )
    project = tmp_path / "project.json"
    scene_only = tmp_path / "molecular-scene.msv"
    with_query = tmp_path / "scene-and-query.msv"
    camera = {"position": [1, 3, 32], "target": [1, 3, 0], "up": [0, 1, 0]}
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with msm.view(source, viewer="MolSysViewer") as original:
        original.shapes.add_sphere(
            center="[0, 0.8, 0] nm", radius="0.15 nm", tag="caller-marker"
        )
        original.selections.add("prepared-ligand", atom_indices=[0, 1, 2])
        original.active_selection.set([0, 2])
        original.set_structure(1)
        original.camera.set_snapshot(camera)
        ph = original.addons.pharmacophoremt
        ph.project.save(project, query_path=query, run_path=run)
        original.save_session(scene_only)
        ph.models.open(query)
        saved_tags = original.shapes.tags()
        assert len(saved_tags) > 1
        original.save_session(with_query)

    with molsysviewer.load_session(with_query) as restored:
        np.testing.assert_allclose(
            puw.get_value(msm.get(restored.molsys, coordinates=True), to_unit="nm"),
            expected_coordinates,
        )
        assert restored.current_structure_index == 1
        assert restored.camera.get_snapshot() == camera
        assert restored.selections.get("prepared-ligand").atom_indices == [0, 1, 2]
        assert restored.active_selection.atom_indices == [0, 2]
        assert restored.shapes.tags() == saved_tags
        expected_state = restored.export_state()
        widget = restored.addons.resolve_panel_widget(
            "pharmacophoremt", "pharmacophore"
        )
        messages = []
        widget.send = messages.append
        widget.on_mount(restored)
        widget.handle_action(
            restored, "open_project", {"path": str(project), "show": False}
        )
        ph = restored.addons.pharmacophoremt
        report = ph.project.last_report()
        assert messages[-1]["selected"] == report["model_id"]
        assert messages[-1]["selected_run"] == report["attachment_id"]
        assert (
            ph.models.export_json(report["model_id"]).encode("utf-8")
            == query.read_bytes()
        )
        assert ph.project.open(project, show=False) == report
        assert restored.export_state() == expected_state
        widget.handle_action(
            restored, "inspect_saved", {"run_id": report["attachment_id"]}
        )
        assert "0 of 2 confirmed" in messages[-1]["progress"]
        widget.on_unmount(restored)

    with molsysviewer.load_session(scene_only) as restored:
        assert restored.shapes.tags() == ["caller-marker"]
        ph = restored.addons.pharmacophoremt
        report = ph.project.open(project)
        tags = restored.shapes.tags()
        assert len(tags) == len(saved_tags)
        assert restored.shapes.get("caller-marker") is not None
        assert ph.project.open(project) == report
        assert restored.shapes.tags() == tags
        ph.scene.remove(report["model_id"])
        assert restored.shapes.tags() == ["caller-marker"]


def test_linked_session_verifies_exact_bytes_before_opening(tmp_path, prepared_run):
    from pharmacophoremt_results import ScreeningRunStore

    query = prepared_run["query_path"]
    run = prepared_run["path"]
    with ScreeningRunStore.create(
        run,
        run_id="project:linked-session",
        query_bytes=query.read_bytes(),
        context=prepared_run["plan"].context,
        manifest_path=prepared_run["manifest"],
    ):
        pass
    session = tmp_path / "scene.msv"
    project = tmp_path / "linked.json"
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as capture:
        capture.load(prepared_run["source"])
        capture.shapes.add_sphere(
            center="[0, 0.8, 0] nm", radius="0.15 nm", tag="saved-marker"
        )
        ph = capture.addons.pharmacophoremt
        ph.models.open(query)
        recorded = capture.export_state()
        capture.save_session(session)
        manifest = ph.project.save(
            project,
            query_path=query,
            run_path=run,
            session_path=session,
            session_has_overlay=True,
        )
        assert manifest["format"] == "pharmacophoremt.viewer-project@2"
        assert manifest["session"]["sha256"] == sha256(session.read_bytes()).hexdigest()

    with molsysviewer.View() as source:
        source.shapes.add_sphere(
            center="[0, 0.8, 0] nm", radius="0.15 nm", tag="current-marker"
        )
        ph = source.addons.pharmacophoremt
        with pytest.raises(ValueError, match="project.open_session"):
            ph.project.open(project)
        receiver, report = ph.project.open_session(project, max_session_bytes=1)
        assert receiver is None and report["assets"][-1]["status"] == "unavailable"
        relocated = session.rename(tmp_path / "relocated.msv")
        receiver, report = ph.project.open_session(project)
        assert receiver is None and report["assets"][-1]["status"] == "missing"
        session.write_bytes(b"!" + relocated.read_bytes()[1:])
        receiver, report = ph.project.open_session(project)
        assert receiver is None and report["assets"][-1]["status"] == "changed"
        assert source.shapes.tags() == ["current-marker"]

        receiver, report = ph.project.open_session(project, session_path=relocated)
        with receiver:
            assert report["status"] == "restored"
            assert receiver.export_state() == recorded
            received = receiver.addons.pharmacophoremt
            assert received.project.last_report() == report
            assert (
                received.models.export_json(report["model_id"]).encode()
                == query.read_bytes()
            )
        assert ph.project.last_report() == report

        widget = source.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        messages = []
        widget.send = messages.append
        widget.on_mount(source)
        widget.handle_action(
            source,
            "open_project",
            {"path": str(project), "session_path": str(relocated)},
        )
        host = source.addons.manager.presentations
        handle = messages[-1]["project_view"]["id"]
        assert not messages[-1]["models"] and not messages[-1]["runs"]
        target = host.get(handle)
        assert target.export_state() == recorded
        assert source.shapes.tags() == ["current-marker"]
        widget.on_unmount(source)
        assert target.closed
        assert not host.records()


@pytest.mark.parametrize("fill_aromatic_disks", [False, True])
def test_project_rebinds_exact_query_shapes_including_renamed_glyphs(
    tmp_path, prepared_run, fill_aromatic_disks
):
    from pharmacophoremt_results import ScreeningRunStore

    query = prepared_run["query_path"]
    run = prepared_run["path"]
    session = tmp_path / "scene.msv"
    empty_session = tmp_path / "before-query.msv"
    project = tmp_path / "bound-overlay.json"
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as capture:
        capture.load(prepared_run["source"])
        capture.shapes.add_sphere(
            center="[0, 0.8, 0] nm", radius="0.15 nm", tag="caller-marker"
        )
        capture.save_session(empty_session)
        ph = capture.addons.pharmacophoremt
        primary = ph.models.add_site(
            "sphere and vector",
            "hb donor",
            center="[0, 0, 0] nm",
            radius="0.2 nm",
            direction=[1, 0, 0],
        )
        key = ph.models.add_site(
            "disk",
            "aromatic ring",
            center="[0.3, 0, 0] nm",
            radius="0.2 nm",
            normal=[0, 0, 1],
            model_id=primary,
        )
        ph.models.save(key, query)
        with ScreeningRunStore.create(
            run,
            run_id="project:bound-overlay",
            query_bytes=query.read_bytes(),
            context={"execution": {"score_method": "checked_pose_coverage"}},
            manifest_path=prepared_run["manifest"],
        ):
            pass
        ph.scene.show(primary)
        independent = set(capture.shapes.tags())
        ph.scene.show(key, alpha=0.25, fill_aromatic_disks=fill_aromatic_disks)
        owned = set(capture.shapes.tags()) - independent
        assert len(owned) == 3
        original_tag = next(tag for tag in owned if tag.endswith(":direction"))
        capture.shapes.set_tag(original_tag, "renamed-direction")
        capture.shapes.hide("renamed-direction")
        owned = owned - {original_tag} | {"renamed-direction"}
        live_references = {
            tag: getattr(capture.shapes.get(tag), "reference", None) for tag in owned
        }
        capture.save_session(session)
        with pytest.raises(ValueError, match="different query revision"):
            ph.project.save(
                project,
                query_path=query,
                run_path=run,
                session_path=session,
                session_overlay_id=primary,
            )
        with pytest.raises(ValueError, match="missing the exact query shape"):
            ph.project.save(
                project,
                query_path=query,
                run_path=run,
                session_path=empty_session,
                session_overlay_id=key,
            )
        manifest = ph.project.save(
            project,
            query_path=query,
            run_path=run,
            session_path=session,
            session_overlay_id=key,
        )
        assert manifest["format"] == "pharmacophoremt.viewer-project@3"
        rows = manifest["session"]["overlay"]["shapes"]
        assert all(
            set(row) == {"tag", "site_index", "profile", "sha256"} for row in rows
        )
        assert {row["tag"] for row in rows} == owned
        assert {(row["site_index"], row["profile"]) for row in rows} == {
            (0, "sphere"),
            (0, "direction marker"),
            (1, "filled aromatic disk" if fill_aromatic_disks else "disk outline"),
        }

    with molsysviewer.View() as source:
        ph = source.addons.pharmacophoremt
        altered = tmp_path / "changed-binding.json"
        bad = json.loads(json.dumps(manifest))
        bad["session"]["overlay"]["shapes"][0]["sha256"] = "0" * 64
        altered.write_text(json.dumps(bad), encoding="utf-8")
        view, report = ph.project.open_session(altered)
        assert view is None and report["assets"][-1]["status"] == "unavailable"

        disk = next(row for row in rows if row["site_index"] == 1)
        wrong_profile = json.loads(json.dumps(manifest))
        for row in wrong_profile["session"]["overlay"]["shapes"]:
            if row["tag"] == disk["tag"]:
                row["profile"] = (
                    "disk outline" if fill_aromatic_disks else "filled aromatic disk"
                )
        altered.write_text(json.dumps(wrong_profile), encoding="utf-8")
        view, report = ph.project.open_session(altered)
        assert view is None and report["assets"][-1]["status"] == "unavailable"
        assert "different display profile" in report["assets"][-1]["detail"]

        view, report = ph.project.open_session(project)
        with view:
            receiver = view.addons.pharmacophoremt
            overlay = report["overlay_id"]
            assert overlay == report["model_id"]
            assert set(view.shapes.tags()) == independent | owned
            assert view.shapes.info(disk["tag"])["alpha"] == pytest.approx(0.25)
            hidden = {
                row["tag"] for row in view.export_state()["shapes"] if row["hidden"]
            }
            assert hidden == {"renamed-direction"}
            if hasattr(view.shapes, "resolve"):
                for tag, original_reference in live_references.items():
                    assert view.shapes.resolve(original_reference) is None
                    assert view.shapes.get(tag).reference != original_reference
                restored_disk = view.shapes.get(disk["tag"])
                view.shapes.delete(restored_disk.tag)
                assert view.history.undo()
                current = view.shapes.resolve(restored_disk.reference)
                assert current is not None and current is not restored_disk
                receiver.scene.set_visible(overlay, False, site_index=1)
                assert not current.info()["visible"]
                receiver.scene.set_visible(overlay, True, site_index=1)
            widget = view.addons.resolve_panel_widget(
                "pharmacophoremt", "pharmacophore"
            )
            messages = []
            widget.send = messages.append
            widget.on_mount(view)
            widget.handle_action(view, "refresh_pharmacophore", {})
            assert messages[-1]["overlay"] == overlay
            widget.handle_action(
                view, "hide_overlay_site", {"overlay_id": overlay, "site_index": 0}
            )
            sphere_tags = {row["tag"] for row in rows if row["site_index"] == 0}
            assert {
                row["tag"] for row in view.export_state()["shapes"] if row["hidden"]
            } == sphere_tags
            receiver.scene.set_visible(overlay, True, site_index=0)
            assert not any(row["hidden"] for row in view.export_state()["shapes"])
            widget.handle_action(view, "hide_overlay", {"overlay_id": overlay})
            assert {
                row["tag"] for row in view.export_state()["shapes"] if row["hidden"]
            } == owned
            widget.handle_action(view, "remove_overlay", {"overlay_id": overlay})
            assert set(view.shapes.tags()) == independent
            assert receiver.models.describe(overlay)["n_sites"] == 2
            widget.on_unmount(view)
        assert not source.shapes.tags()


def test_show_model_routes_aromatic_disk_appearance_through_native_glyphs():
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        ph = view.addons.pharmacophoremt
        model = ph.models.add_site(
            "disk",
            "aromatic ring",
            center="[2,4,6] angstrom",
            radius="1.5 angstrom",
            normal=[0, 2, 0],
        )
        model = ph.models.add_site(
            "sphere",
            "aromatic ring",
            center="[0,0,1] nm",
            radius="0.2 nm",
            model_id=model,
        )
        model = ph.models.add_site(
            "disk",
            "hb acceptor",
            center="[3,4,5] nm",
            radius="0.2 nm",
            normal=[0, 0, 1],
            model_id=model,
        )
        native = ph.models.export_json(model)
        marker = view.shapes.add_sphere(
            center="[0,0,0] nm", radius="0.1 nm", tag="caller-marker"
        )
        assert ph.scene.show(model) == model
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append

        with puw.context(standard_units=["pm", "fs", "radians"]):
            widget.handle_action(
                view,
                "show_model",
                {
                    "model_id": model,
                    "fill_aromatic_disks": True,
                    "overlay_opacity": 0.3,
                },
            )
        assert "filled aromatic disk" in replies[-1]["message"]
        owned = [
            row
            for row in view.export_state()["shapes"]
            if row.get("owner") == "pharmacophoremt"
        ]
        assert [row["op"] for row in owned] == [
            "add_pharmacophore_features",
            "add_sphere",
            "add_rings",
        ]
        options = owned[0]["options"]
        np.testing.assert_allclose(options["centers"], [[2, 4, 6]])
        np.testing.assert_allclose(options["radii"], [1.5])
        assert options["kinds"] == ["aromatic"]
        assert options["directions"] == [[0, 1, 0]]
        assert options["alphas"] == [0.3]
        assert owned[1]["options"]["alpha"] == owned[2]["options"]["alpha"] == 0.3
        assert view.shapes.get(marker.tag) is marker
        assert ph.models.export_json(model) == native

        tags = view.shapes.tags()
        with pytest.raises(TypeError, match="Fill aromatic disks"):
            ph.scene.show(model, fill_aromatic_disks="yes")
        with pytest.raises(ValueError, match="Alpha"):
            ph.scene.show(model, alpha=-0.1, fill_aromatic_disks=True)
        assert view.shapes.tags() == tags


def test_panel_model_comparison_pages_and_focus_keeps_compared_revisions(monkeypatch):
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        ph = view.addons.pharmacophoremt
        marker = view.shapes.add_sphere(
            center="[0,1,0] nm", radius="0.1 nm", tag="caller-marker"
        )
        ids = []
        for name, shift, last in [("Reference", 0, 30), ("Candidate", 0.04, 31)]:
            model = Pharmacophore(name=name)
            for x in [0, *(index + shift for index in range(1, 21)), last]:
                model.add_interaction_site(
                    HydrophobicSphere(
                        center=puw.quantity([x, 0, 0], "nm"), radius="0.2 nm"
                    )
                )
            ids.append(ph.models.add(model))
        reference, candidate = ids
        different_model = ph.models.add(_make_pharmacophore(), name="Another revision")
        assert ph.models.last_panel_comparison() is None
        native_compare = ph.models.compare
        direct = native_compare(reference, candidate, distance_tolerance="0.1 nm")
        calls, focused, replies = [], [], []

        def compare(*args, **kwargs):
            calls.append((args, kwargs))
            return native_compare(*args, **kwargs)

        def record_focus(shape):
            focused.append(shape)

        monkeypatch.setattr(ph.models, "compare", compare)
        monkeypatch.setattr(type(marker), "focus", record_focus)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        widget.send = replies.append

        def action(action_id, **payload):
            widget.handle_action(view, action_id, payload)
            return replies[-1]

        settings = dict(
            model_id=reference, candidate=candidate, distance_tolerance="0.1 nm"
        )
        refused = action("compare_models", **settings)
        assert "same coordinate system" in refused["model_comparison_status"]
        first = action("compare_models", shared_frame=True, **settings)[
            "model_comparison_page"
        ]
        token = first["token"]
        assert first["similarity"] == direct["similarity"]
        assert first["names"] == {"reference": "Reference", "candidate": "Candidate"}
        assert first["counts"] == {"pairs": 21, "reference": 1, "candidate": 1}
        assert first["tolerance_nm"] == pytest.approx(0.1)
        assert len(first["rows"]) == 20 and first["next_offset"] == 20
        assert first["rows"][0]["distance_nm"] == 0
        second = action(
            "page_model_comparison", comparison_token=token, scope="pairs", offset=20
        )["model_comparison_page"]
        (pair,) = second["rows"]
        assert pair["reference"]["index"] == pair["candidate"]["index"] == 20
        assert pair["distance_nm"] == pytest.approx(0.04)
        assert second["previous_offset"] == 0 and second["next_offset"] is None
        for role in ("reference", "candidate"):
            page = action(
                "page_model_comparison", comparison_token=token, scope=role, offset=0
            )["model_comparison_page"]
            assert page["rows"] == [
                {role: {"index": 21, "features": ["hydrophobicity"]}}
            ]
        assert calls == [((reference, candidate), {"distance_tolerance": "0.1 nm"})]
        assert view.shapes.tags() == [marker.tag]

        saved = ph.models.last_panel_comparison(skip_digestion=True)
        assert (saved["reference_model_id"], saved["candidate_model_id"]) == (
            reference,
            candidate,
        )
        assert saved["report"]["n_matches"] == direct["n_matches"]
        saved["report"]["matches"].clear()
        assert len(ph.models.last_panel_comparison()["report"]["matches"]) == 21

        invalid = action(
            "focus_comparison_site",
            comparison_token=token,
            role="reference",
            site_index=True,
        )
        assert "Choose a site" in invalid["model_comparison_status"]
        missing_overlay = action(
            "focus_comparison_site",
            comparison_token=token,
            role="reference",
            site_index=20,
        )
        assert "Show the reference model" in missing_overlay["model_comparison_status"]
        assert view.shapes.tags() == [marker.tag]
        shown = action(
            "show_comparison_model",
            comparison_token=token,
            role="reference",
            model_id=different_model,
        )
        assert shown["model_comparison_status"] == "Showing reference model."
        focus = action(
            "focus_comparison_site",
            comparison_token=token,
            role="reference",
            site_index=20,
            model_id=different_model,
        )
        assert focus["model_comparison_status"] == "Focused reference site 20."
        (shape,) = focused
        np.testing.assert_allclose(
            puw.get_value(shape.get_center(), to_unit="nm"), [20, 0, 0]
        )
        assert set(ph._overlays) == {reference}
        view.shapes.delete(shape.tag)
        action("show_comparison_model", comparison_token=token, role="reference")
        assert len(view.shapes.tags()) == 23
        assert shape.tag not in view.shapes.tags()
        tags = view.shapes.tags()
        restored = action("refresh_pharmacophore")["model_comparison_page"]
        assert restored["token"] == token and restored["offset"] == 0
        action(
            "compare_models",
            model_id=reference,
            candidate=different_model,
            shared_frame=True,
        )
        stale = action(
            "focus_comparison_site",
            comparison_token=token,
            role="candidate",
            site_index=0,
        )
        assert "no longer current" in stale["model_comparison_status"]
        assert focused == [shape] and view.shapes.tags() == tags
        assert view.shapes.get(marker.tag) is marker


@contextmanager
def _placed_pose_control():
    import molsysmt as msm

    placed = np.array([[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]])
    source = msm.convert(
        msm.convert("smiles:CCC", to_form="rdkit.Mol"), to_form="molsysmt.MolSys"
    )
    source.structures.append(
        coordinates=puw.quantity(
            [placed, placed + [2, 0, 0], placed + [0.02, 0, 0]], "nm"
        )
    )
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with msm.view(source, viewer="MolSysViewer") as view:
        ph = view.addons.pharmacophoremt
        query = ph.modeler.from_ligand(
            source, features=["hydrophobicity"], radius="0.08 nm"
        )
        query_id = ph.models.add(query, name="Hydrophobic sites")
        model_id = ph.models.add_site(
            "sphere",
            "excluded volume",
            center="[0.32, 0, 0] nm",
            radius="0.009 nm",
            model_id=query_id,
        )
        yield source, view, ph, query_id, model_id, placed


def test_panel_placed_pose_links_native_evidence(monkeypatch):
    import molsysmt as msm

    with _placed_pose_control() as (source, view, ph, other_id, model_id, _):
        marker = view.shapes.add_sphere(
            center="[0,1,0] nm", radius="0.1 nm", tag="caller-marker"
        )
        replies, focused = [], []

        def record_focus(shape):
            focused.append(shape)

        monkeypatch.setattr(type(marker), "focus", record_focus)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        widget.send = replies.append
        widget.on_mount(view)

        def action(kind, **values):
            widget.handle_action(view, kind, values)
            return replies[-1]

        def evaluate(chemical_state="reference"):
            review = action(
                "review_evaluate",
                model_id=model_id,
                selection="all",
                chemical_state=chemical_state,
            )["review"]
            return action("confirm_source", review=review)["placed_page"]

        def page(group, result):
            return action(
                "page_placed_evidence",
                group=group,
                offset=0,
                placed_token=result["token"],
            )["placed_page"]

        first = evaluate()
        assert first["status"] == "matched"
        assert first["fit_value"] == 1.0
        assert first["counts"] == {"assignments": 1, "missing": 0, "clashes": 0}
        assert page("clashes", first)["rows"] == []
        report = ph.screening.last_panel_evaluation()
        assert report["model_id"] == model_id
        row = first["rows"][0]
        native = report["report"]["assignments"][0]
        assert row["site_index"] == native["site_index"]
        assert row["atom_indices"] == native["atom_indices"]
        assert row["distance_nm"] == pytest.approx(0)
        target = {
            "placed_token": first["token"],
            "group": "assignments",
            "evidence_index": 0,
            "model_id": other_id,
        }
        assert (
            "Show the evaluated query"
            in action("focus_placed_site", **target)["placed_status"]
        )
        assert action("show_placed_query", **target)["placed_status"] == (
            "Showing the evaluated query."
        )
        assert set(ph._overlays) == {model_id}
        assert action("focus_placed_site", **target)["placed_status"] == (
            f"Focused query site {row['site_index']}."
        )
        (shape,) = focused
        assert shape is view.shapes.get(ph._overlays[model_id]["records"][0]["tag"])
        assert "Selected" in action("select_placed_atoms", **target)["placed_status"]
        assert view.active_selection.atom_indices == row["atom_indices"]
        assert (
            ph.screening.select_last_panel_evaluation_atoms("assignments", 0)
            == (native["atom_indices"])
        )
        malformed = action("select_placed_atoms", **{**target, "evidence_index": True})
        assert "Choose an evidence row" in malformed["placed_status"]

        widget.on_unmount(view)
        widget.on_mount(view)
        assert action("refresh_pharmacophore")["placed_page"] == first
        view.set_structure(1)
        assert page("assignments", first) == first
        assert (
            "Return to the evaluated"
            in action("select_placed_atoms", **target)["placed_status"]
        )
        missing = evaluate()
        assert missing["status"] == "not_matched" and missing["fit_value"] == 0.0
        missing_rows = page("missing", missing)["rows"]
        assert [item["site_index"] for item in missing_rows] == (
            ph.screening.last_panel_evaluation()["report"]["missing_essential_sites"]
        )
        assert len(missing_rows) == 1
        assert (
            "Inspect the latest"
            in action("focus_placed_site", **target)["placed_status"]
        )

        view.set_structure(2)
        clash = evaluate()
        assert clash["status"] == "not_matched" and clash["fit_value"] == 1.0
        assert clash["counts"] == {"assignments": 1, "missing": 0, "clashes": 1}
        (veto,) = page("clashes", clash)["rows"]
        assert veto["atom_indices"] == [2]
        assert clash["rows"][0]["distance_nm"] == pytest.approx(0.02)
        assert ph.screening.select_last_panel_evaluation_atoms("clashes", 0) == [2]
        assert view.active_selection.atom_indices == [2]
        assert view.shapes.get(marker.tag) is marker

        states = source.chemical_states
        alternate = states._append_state(states._states[0].copy())
        msm.set(source, structure_chemical_state_index=[0, 0, alternate])
        view.load(source, mode="replace")
        view.set_structure(2)
        with pytest.raises(ValueError, match="Return to the evaluated"):
            ph.screening.select_last_panel_evaluation_atoms("clashes", 0)
        alternate_result = evaluate("structure")
        assert page("clashes", alternate_result)["rows"] == [veto]
        with pytest.raises(ValueError, match="different chemical state"):
            ph.screening.select_last_panel_evaluation_atoms("clashes", 0)


def test_viewer_frame_plot_reads_native_evidence_and_owns_only_its_card(monkeypatch):
    from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError
    from pharmacophoremt.screening import PoseEvaluator
    from phmt_test_support.absence_inputs import system

    with _placed_pose_control() as (_, view, ph, _, model_id, placed):
        view.trajectory_plot.show([3, 2, 1], tag="caller-owned")
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        sent = []
        widget.send = sent.append
        widget.on_mount(view)
        values = {
            "model_id": model_id,
            "selection": "all",
            "chemical_state": "reference",
        }
        widget.handle_action(view, "review_frame_scores", values)
        token = sent[-1]["review"]
        assert "all 3 loaded structures" in sent[-1]["result"]
        widget.handle_action(view, "confirm_source", dict(values, review=token))
        assert "3 of 3 structures scored" in sent[-1]["result"]
        assert sent[-1]["score_page"]["structure_index"] == 0
        analysis = ph.screening.frame_score_report()
        assert [frame["score"] for frame in analysis["frames"]] == [1.0, 0.0, 1.0]
        assert analysis["frames"][2]["report"]["excluded_volume_clashes"]
        assert analysis["frames"][2]["report"]["status"] == "not_matched"
        visible = {card["tag"]: card for card in view.trajectory_plot.records()}
        assert len(visible) == 2
        (owned,) = [card for tag, card in visible.items() if tag != "caller-owned"]
        assert owned["series"][0]["values"] == [1.0, 0.0, 1.0]
        assert (
            owned["series"][0]["observation"]["query_sha256"]
            == analysis["query_sha256"]
        )

        original_evaluate = PoseEvaluator.evaluate

        @wraps(original_evaluate)
        def fail_one(self, *args, **kwargs):
            if kwargs.get("structure_index") == 1:
                raise PoseEvaluationError(
                    pose_id=0, stage="source", reason="synthetic unavailable structure"
                )
            return original_evaluate(self, *args, **kwargs)

        def forbidden(*args, **kwargs):
            pytest.fail(
                "Viewing retained structure evidence must not invoke the evaluator"
            )

        monkeypatch.setattr(PoseEvaluator, "evaluate", forbidden)
        view.set_structure(1)
        assert sent[-1]["type"] == "phmt-frame-score"
        assert (
            "Structure 1" in sent[-1]["frame_score"]
            and "coverage 0" in sent[-1]["frame_score"]
        )
        assert "Missing essential sites: [" in sent[-1]["frame_score"]
        assert sent[-1]["score_page"]["structure_index"] == 1
        assert sent[-1]["score_page"]["counts"]["missing"] == 1
        widget.on_unmount(view)
        previous = len(sent)
        view.set_structure(2)
        assert len(sent) == previous
        widget.on_mount(view)
        widget.handle_action(view, "refresh_pharmacophore", {})
        assert "Structure 2" in sent[-1]["frame_score"]
        assert sent[-1]["score_page"]["counts"]["clashes"] == 1

        monkeypatch.setattr(PoseEvaluator, "evaluate", fail_one)
        incomplete = ph.screening.plot_frame_scores(model_id, selection="all")
        assert incomplete["plotted"] is False
        assert [frame["score"] for frame in incomplete["frames"]] == [1.0, None, 1.0]
        view.set_structure(1)
        assert "Unscored · source" in sent[-1]["frame_score"]
        assert "synthetic unavailable structure" in sent[-1]["frame_score"]
        assert sent[-1]["score_page"] is None
        with pytest.raises(ValueError, match="no scored pose evidence"):
            ph.screening.select_scored_structure_atoms("assignments", 0)
        assert [card["tag"] for card in view.trajectory_plot.records()] == [
            "caller-owned"
        ]
        other = system("CCC", placed)
        other.structures.append(coordinates=puw.quantity([placed, placed], "nm"))
        view.load(other, mode="replace")
        assert not ph.screening.frame_score_report()["source_current"]
        widget.handle_action(view, "refresh_pharmacophore", {})
        assert "historical" in sent[-1]["frame_score"]
        assert sent[-1]["score_page"] is None
        ph.screening.clear_frame_scores()
        assert ph.screening.frame_score_report() is None
        widget.on_unmount(view)


def test_score_evidence_keeps_the_evaluated_query_and_displayed_structure(monkeypatch):
    import molsysmt as msm

    from pharmacophoremt.screening import PoseEvaluator

    with _placed_pose_control() as (source, view, ph, other_id, model_id, _):
        marker = view.shapes.add_sphere(
            center="[0,1,0] nm", radius="0.1 nm", tag="caller-marker"
        )
        focused, replies = [], []

        def record_focus(shape):
            focused.append(shape)

        monkeypatch.setattr(type(marker), "focus", record_focus)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        widget.send = replies.append
        widget.on_mount(view)

        def action(kind, **values):
            widget.handle_action(view, kind, values)
            return replies[-1]

        def option(page, **values):
            return {
                "evidence_source": "score",
                "placed_token": page["token"],
                "model_id": other_id,
                "evidence_index": 0,
                **values,
            }

        review = action(
            "review_evaluate",
            model_id=other_id,
            selection="all",
            chemical_state="reference",
        )["review"]
        placed = action("confirm_source", review=review)["placed_page"]
        query = ph.models.get(model_id)
        report = ph.screening.plot_frame_scores(query, selection="all")
        assert report["model_id"] is None
        assert set(ph._models) == {other_id, model_id}
        initial = replies[-1]["score_page"]
        query.name = "Changed caller model"

        def forbidden(*args, **kwargs):
            pytest.fail("Inspecting structure scores must reuse the native evaluation.")

        with monkeypatch.context() as patch:
            patch.setattr(PoseEvaluator, "evaluate", forbidden)
            view.set_structure(1)
            stale = action(
                "select_placed_atoms", **option(initial, group="assignments")
            )
            assert "currently displayed structure" in stale["score_status"]
            assert view.active_selection.atom_indices == []
            missing = action("refresh_pharmacophore")["score_page"]
            missing_page = action(
                "page_placed_evidence", **option(missing, group="missing", offset=0)
            )["score_page"]
            assert missing_page["rows"] == [
                {"evidence_index": 0, "site_index": 0, "features": ["hydrophobicity"]}
            ]

            view.set_structure(2)
            current = replies[-1]["score_page"]
            assert current["fit_value"] == 1 and current["status"] == "not_matched"
            assert current["rows"][0]["distance_nm"] == pytest.approx(0.02)
            clash = option(current, group="clashes", offset=0)
            assert action("page_placed_evidence", **clash)["score_page"]["rows"] == [
                {
                    "evidence_index": 0,
                    "site_index": 1,
                    "features": ["excluded volume"],
                    "atom_indices": [2],
                }
            ]
            assert action("show_placed_query", **clash)["score_status"] == (
                "Showing the evaluated query."
            )
            (rendered_id,) = set(ph._overlays)
            assert rendered_id not in (model_id, other_id)
            assert (
                sha256(ph.models.export_json(rendered_id).encode()).hexdigest()
                == report["query_sha256"]
            )
            focus = action("focus_placed_site", **clash)
            assert focus["score_status"] == "Focused query site 1."
            assert "score_page" not in focus
            assert focused == [ph._overlays[rendered_id]["records"][1]["layer"]]
            assert "Selected" in action("select_placed_atoms", **clash)["score_status"]
            assert ph.screening.select_scored_structure_atoms("clashes", 0) == [2]
            assert view.active_selection.atom_indices == [2]
            assert view.shapes.get(marker.tag) is marker
            assert action("refresh_pharmacophore")["placed_page"] == placed
            assert ph.screening.last_panel_evaluation()["model_id"] == other_id

        states = source.chemical_states
        alternate = states._append_state(states._states[0].copy())
        msm.set(source, structure_chemical_state_index=[0, 0, alternate])
        view.load(source, mode="replace")
        view.set_structure(2)
        ph.screening.plot_frame_scores(
            model_id, selection="all", chemical_state="structure"
        )
        updated = replies[-1]["score_page"]
        assert updated["structure_index"] == 2 and updated["token"] != current["token"]
        with pytest.raises(ValueError, match="different chemical state"):
            ph.screening.select_scored_structure_atoms("clashes", 0)
        action("clear_frame_scores")
        assert replies[-1]["score_page"] is None
        assert action("refresh_pharmacophore")["placed_page"] == placed
        widget.on_unmount(view)


def test_portable_frame_scores_replay_independently_on_exact_trajectory(
    tmp_path, monkeypatch
):
    import molsysmt as msm

    from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError
    from pharmacophoremt.screening import PoseEvaluator
    from phmt_test_support.absence_inputs import system

    placed = np.array([[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]])
    original_evaluate = PoseEvaluator.evaluate
    source = system("CCC", placed)
    source.structures.append(
        coordinates=puw.quantity([placed + [2, 0, 0], placed], "nm")
    )
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with msm.view(source, viewer="MolSysViewer") as view:
        ph = view.addons.pharmacophoremt
        query = ph.modeler.from_ligand(
            source, features=["hydrophobicity"], radius="0.08 nm"
        )
        model = ph.models.add(query)
        direct = ph.screening.score_frames(query, source, structure_index=1)
        assert direct["selection_frame"] == 1
        assert [row["score"] for row in direct["frames"]] == [1, 0, 1]
        assert not view.trajectory_plot.records()
        view.set_structure(1)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        sent = []
        widget.send = sent.append
        widget.on_mount(view)
        path = tmp_path / "trajectory.h5msm"
        widget.handle_action(
            view,
            "review_frame_scores",
            {
                "model_id": model,
                "selection": "all",
                "chemical_state": "reference",
                "source_snapshot": str(path),
            },
        )
        widget.handle_action(
            view, "confirm_source", {"review": sent[-1]["review"], "model_id": model}
        )
        source_recipe = sent[-1]["source_recipe"]
        assert sent[-1]["trajectory_view"]["slot"] == "capture"
        assert source_recipe["options"]["structure_index"] == 1
        assert source_recipe["options"]["score_method"] == "checked_pose_coverage@1"
        assert ph.screening.frame_score_report() is None
        assert view.current_structure_index == 1 and not view.trajectory_plot.records()
        widget.on_unmount(view)

    relocated = path.rename(tmp_path / "relocated.h5msm")
    with molsysviewer.demo["dialanine"] as receiver:
        workspace = receiver.addons.pharmacophoremt
        receiver.shapes.add_sphere(
            center="[0, 0, 0] nm", radius="0.15 nm", tag="unrelated"
        )
        widget = receiver.addons.resolve_panel_widget(
            "pharmacophoremt", "pharmacophore"
        )
        messages = []
        widget.send = messages.append
        widget.on_mount(receiver)
        values = {
            "text": json.dumps(source_recipe),
            "base_dir": str(tmp_path),
            "replay_request": 4,
        }
        widget.handle_action(receiver, "replay_recipe", values)
        assert "trajectory.h5msm · missing" in messages[-1]["replay_result"]["text"]
        widget.handle_action(
            receiver, "replay_recipe", {**values, "paths": {"source": str(relocated)}}
        )
        result = messages[-1]["replay_result"]
        assert "Structure 1 · coverage 0" in result["text"]
        assert result["trajectory_view"]["slot"] == "replay"

        def forbidden(*args, **kwargs):
            pytest.fail(
                "Preparing and navigating the child must use the retained report."
            )

        monkeypatch.setattr(PoseEvaluator, "evaluate", forbidden)
        widget.handle_action(
            receiver,
            "prepare_trajectory_view",
            {"trajectory_token": result["trajectory_view"]["token"]},
        )
        handle = messages[-1]["trajectory_view"]["handle"]
        host = receiver.addons.manager.presentations
        child = host.get(handle)
        assert child.addons.is_enabled("pharmacophoremt")
        child_report = child.addons.pharmacophoremt.screening.frame_score_report()
        assert child_report["source_current"] and child_report["plotted"]
        assert child_report["source_sha256"] == source_recipe["source"]["sha256"]
        assert [row["score"] for row in child_report["frames"]] == [1, 0, 1]
        assert (
            child.trajectory_plot.records()[0]["series"][0]["observation"][
                "source_sha256"
            ]
            == child_report["source_sha256"]
        )
        child_widget = child.addons.resolve_panel_widget(
            "pharmacophoremt", "pharmacophore"
        )
        child_replies = []
        child_widget.send = child_replies.append
        child_widget.on_mount(child)
        child.set_structure(1)
        assert child_replies[-1]["score_page"]["structure_index"] == 1
        assert child_replies[-1]["score_page"]["counts"]["missing"] == 1
        child_widget.on_unmount(child)
        assert (
            child.current_structure_index == 1 and receiver.current_structure_index == 0
        )
        assert (
            receiver.shapes.tags() == ["unrelated"]
            and workspace.screening.frame_score_report() is None
        )
        widget.on_unmount(receiver)
        assert host.records() == []

        @wraps(original_evaluate)
        def unavailable(self, *args, **kwargs):
            if kwargs.get("structure_index") == 1:
                raise PoseEvaluationError(
                    pose_id=0, stage="source", reason="unavailable control frame"
                )
            return original_evaluate(self, *args, **kwargs)

        monkeypatch.setattr(PoseEvaluator, "evaluate", unavailable)
        partial = workspace.recipes.replay(source_recipe, paths={"source": relocated})[
            "result"
        ]
        handle = workspace.scene.prepare_frame_scores(partial)
        child = host.get(handle)
        assert child.trajectory_plot.records() == []
        report = child.addons.pharmacophoremt.screening.frame_score_report()
        assert not report["plotted"]
        assert [row["score"] for row in report["frames"]] == [1, None, 1]
        assert (
            "unavailable control frame"
            in report["frames"][1]["report"]["error"]["message"]
        )
        host.close(handle)


def test_complex_model_from_stored_native_observations(tmp_path):
    import molsysmt as msm

    from tests.test_pose_evaluation import system

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    source = system()
    source.interactions = {
        "contacts": msm.interactions.hydrophobic.get_hydrophobic_interactions(
            source,
            selection=[0, 1, 2],
            selection_2=[3, 4, 5],
            structure_indices=[0],
            selection_mode="between",
            pbc=False,
        ),
    }
    view = msm.view(source, viewer="MolSysViewer")
    work = view.addons.pharmacophoremt
    query = work.modeler.from_complex(["contacts"], selection=[0, 1, 2])
    assert query.n_interaction_sites == 1
    assert query.metadata["components"][0]["label"] == "contacts"
    assert query.interaction_sites[0].feature_name == "hydrophobicity"

    widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
    sent = []
    widget.send = sent.append
    widget.handle_action(
        view,
        "review_complex",
        {
            "model_id": None,
            "selection": [0, 1, 2],
            "chemical_state": "reference",
            "interaction_names": ["contacts"],
            "source_snapshot": str(tmp_path / "exact-complex.h5msm"),
        },
    )
    assert "Stored analyses: contacts" in sent[-1]["result"]
    widget.handle_action(view, "confirm_source", {"review": sent[-1]["review"]})
    assert work.models.get(sent[-1]["selected"]).n_interaction_sites == 1
    recipe = next(
        state["source_recipe"] for state in reversed(sent) if state.get("source_recipe")
    )
    with molsysviewer.View() as receiver:
        portable = receiver.addons.pharmacophoremt.recipes.replay(
            recipe, base_dir=tmp_path
        )
        assert portable["result"].n_interaction_sites == 1
        assert portable["result"].metadata["components"][0]["label"] == "contacts"


@pytest.mark.parametrize("method", ["aligned", "aligned_cliques", "rigid"])
def test_studio_consensus_uses_distinct_ligands_and_returns_native_models(
    method, tmp_path
):
    import molsysmt as msm

    from phmt_test_support.absence_inputs import COORDINATES, SMILES, system

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    atoms = len(COORDINATES)
    shift = [0.04, 0, 0] if method != "rigid" else [2, 1, 3]
    coordinates = np.concatenate((COORDINATES, COORDINATES + shift))
    with msm.view(
        system(f"{SMILES}.{SMILES}", coordinates), viewer="MolSysViewer"
    ) as view:
        workspace = view.addons.pharmacophoremt
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        widget.on_mount(view)
        payload = {
            "model_id": None,
            "chemical_state": "reference",
            "selections": [f"atom_index < {atoms}", f"atom_index >= {atoms}"],
            "method": method,
            "min_support": 2,
            "distance_tolerance": "0.15 nm",
            "aligned_frame": method != "rigid",
            "source_snapshot": str(tmp_path / "consensus.h5msm")
            if method == "aligned"
            else None,
        }
        widget.handle_action(view, "review_consensus", payload)
        assert "ligand 2: 8 atoms" in replies[-1]["result"]
        widget.handle_action(view, "confirm_source", {"review": replies[-1]["review"]})
        revision = workspace.models.get(replies[-1]["selected"])
        assert revision.n_interaction_sites >= 3
        widget.handle_action(
            view, "inspect_model", {"model_id": replies[-1]["selected"]}
        )
        assert "supported by ligand-1, ligand-2" in replies[-1]["sites"]
        assert any(
            "ph.modeler.from_ligands" in reply.get("recipe", "") for reply in replies
        )
        if method == "aligned":
            recipe = next(
                reply["source_recipe"]
                for reply in reversed(replies)
                if reply.get("source_recipe")
            )
            with molsysviewer.View() as receiver:
                portable = receiver.addons.pharmacophoremt.recipes.replay(
                    recipe, base_dir=tmp_path
                )
                assert (
                    portable["result"].n_interaction_sites
                    == revision.n_interaction_sites
                )
        with pytest.raises(ValueError, match="overlaps"):
            workspace.modeler.from_ligands(selections=[[0, 1], [1, 2]])
        widget.on_unmount(view)


def test_rigid_pose_views_capture_the_source_selection_and_own_their_lifetime(tmp_path):
    import molsysmt as msm

    from phmt_test_support.absence_inputs import COORDINATES, moved, reference

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    source, query = reference()
    candidate = moved(source)
    order = [7, 5, 3, 2, 0, 4, 6, 1]
    with msm.view(candidate, viewer="MolSysViewer") as view:
        workspace = view.addons.pharmacophoremt
        host = view.addons.manager.presentations
        before = puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="nm")
        inspection = workspace.screening.evaluate_poses(query, selection=order)
        assert inspection["report"]["status"] == "matched"
        assert inspection["pose_errors"] == {}
        assert inspection["query"].molecular_system is None
        np.testing.assert_allclose(
            puw.get_value(
                msm.get(inspection["original"], coordinates=True), to_unit="nm"
            ),
            before,
        )
        np.testing.assert_allclose(
            puw.get_value(
                msm.get(inspection["fitted"], coordinates=True), to_unit="nm"
            ),
            [COORDINATES],
            atol=1e-11,
        )
        label = workspace.models.add(query)
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        widget.on_mount(view)
        widget.handle_action(
            view,
            "review_rigid_pose",
            {
                "model_id": label,
                "selection": "all",
                "chemical_state": "reference",
                "max_trials": 1000,
            },
        )
        widget.handle_action(view, "confirm_source", {"review": replies[-1]["review"]})
        assert "matched · fit" in replies[-1]["result"]
        assert replies[-1]["pose_views"]["poses"] == ["original", "fitted"]
        widget.handle_action(view, "prepare_pose", {"pose": "fitted"})
        handle = replies[-1]["pose_views"]["handles"]["fitted"]
        child = host.get(handle)
        assert child.shapes.tags()
        widget.handle_action(view, "prepare_pose", {"pose": "fitted"})
        assert replies[-1]["pose_views"]["handles"]["fitted"] == handle
        np.testing.assert_allclose(
            puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="nm"), before
        )
        widget.on_unmount(view)
        assert child.closed
        assert host.records() == []
        assert workspace.screening.last_studio_fit()["report"]["status"] == "matched"
        remounted = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        remounted.send = replies.append
        remounted.on_mount(view)
        remounted.handle_action(view, "refresh_pharmacophore", {})
        assert replies[-1]["pose_views"]["poses"] == ["original", "fitted"]
        assert replies[-1]["pose_views"]["handles"] == {}
        remounted.on_unmount(view)
        placed = workspace.screening.evaluate_poses(query, source)
        assert placed["report"]["status"] == "matched"
        assert placed["fitted"] is None
        with pytest.raises(ValueError, match="no fitted pose"):
            workspace.scene.prepare_pose(placed, pose="fitted")
        recipe, fitted = workspace.recipes.capture_source(
            tmp_path / "fit-source.h5msm",
            "evaluate_poses",
            pharmacophore=query,
            options={
                "selection": order,
                "structure_index": 0,
                "chemical_state": "reference",
                "method": "rigid",
                "evaluator_options": {"max_trials": 1000},
            },
        )
        with molsysviewer.View() as receiver:
            result = receiver.addons.pharmacophoremt.recipes.replay(
                recipe, base_dir=tmp_path
            )["result"]
            assert result["report"]["status"] == fitted["report"]["status"] == "matched"
            assert result["report"]["selected_atom_indices"] == order
            np.testing.assert_allclose(
                puw.get_value(
                    msm.get(result["fitted"], coordinates=True), to_unit="nm"
                ),
                [COORDINATES],
                atol=1e-11,
            )


def test_pose_presentation_rejects_chemistry_the_host_cannot_render(monkeypatch):
    import molsysmt as msm

    from phmt_test_support.absence_inputs import system

    new_view = molsysviewer.new_view

    def legacy_new_view(molecular_system, *, view):
        return new_view(molecular_system, view=view)

    monkeypatch.setattr(molsysviewer, "new_view", legacy_new_view)

    source = system("CC", [[0, 0, 0], [0.15, 0, 0]])
    alternate = source.chemical_states.append_state()
    msm.set(source, element="atom", chemical_state=alternate, formal_charge=[-1, 0])
    msm.set(source, structure_chemical_state_index=[alternate])
    assert msm.get(source, reference_chemical_state_index=True) == 0
    assert list(msm.get(source, chemical_state="structure", formal_charge=True)) == [
        -1,
        0,
    ]
    assert list(msm.get(source, formal_charge=True)) == [0, 0]

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        original = {"original": source, "query": _make_pharmacophore()}
        scene = view.addons.pharmacophoremt.scene
        host = view.addons.manager.presentations
        for state in (alternate, "structure"):
            with pytest.raises(ValueError, match="explicit chemical-state projection"):
                scene.prepare_pose(dict(original, report={"chemical_state": state}))
        assert host.records() == []
        handle = scene.prepare_pose(dict(original, report={"chemical_state": 0}))
        assert host.get(handle).molsys.get_n_atoms() == 2


@pytest.mark.skipif(
    "chemical_state" not in signature(molsysviewer.new_view).parameters,
    reason="requires the Viewer explicit chemical-state projection contract",
)
def test_pose_presentation_uses_the_evaluated_projected_chemistry():
    import molsysmt as msm

    from molsysviewer_pharmacophoremt.workspace import _capture_poses
    from phmt_test_support.absence_inputs import system

    xyz = np.array([[0, 0, 0.4], [0, 0, 0], [0.13, 0, 0], [0, 0.13, 0]])
    source = system("[He].CN.O", xyz)
    source.structures.append(coordinates=puw.quantity([xyz + 0.2], "nm"))
    states = source.chemical_states
    alternate = states.append_state()
    states.add_bonds([[1, 3]], chemical_state=alternate)
    msm.set(
        source, element="atom", chemical_state=alternate, formal_charge=[0, 0, 0, -1]
    )
    msm.set(source, structure_chemical_state_index=[0, alternate])
    shifted = xyz[[1, 2, 3]] + 0.3
    report = {
        "structure_index": 1,
        "selected_atom_indices": [1, 2, 3],
        "alignment": {
            "structure_index": 1,
            "selected_atom_indices": [1, 2, 3],
            "aligned_atom_coordinates": puw.QuantityRecord.from_quantity(
                puw.quantity([shifted], "nm")
            ).to_dict(),
        },
    }
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.new_view(source) as view:
        view.shapes.add_sphere(center="[0, 0, 0] nm", radius="0.1 nm", tag="caller")
        host = view.addons.manager.presentations
        scene = view.addons.pharmacophoremt.scene
        for policy, pose, coordinates in (
            ("structure", "original", xyz[[1, 2, 3]] + 0.2),
            (alternate, "fitted", shifted),
        ):
            inspection = _capture_poses(
                source, _make_pharmacophore(), {**report, "chemical_state": policy}
            )
            assert inspection["pose_errors"] == {}
            with host.get(scene.prepare_pose(inspection, pose=pose)) as child:
                assert child.chemical_state_index == alternate
                payload = child._current_molecular_projection.materialize()["payload"]
                assert payload["atoms"]["formal_charge"] == [0, 0, -1]
                assert list(
                    zip(payload["bonds"]["indexA"], payload["bonds"]["indexB"])
                ) == [(0, 2)]
                sent = []
                child.widget.send = lambda message, buffers=None: sent.append(message)
                child._handle_frontend_event(
                    {
                        "event": "ready",
                        "capabilities": {
                            "binary_structure_data": [1],
                            "max_buffer_bytes": 1024**2,
                        },
                    }
                )
                stream = next(
                    message["metadata"]
                    for message in sent
                    if message["op"] == "structure_data_begin"
                )
                assert stream["atoms"]["formal_charge"] == [0, 0, -1]
                assert list(
                    zip(stream["bonds"]["indexA"], stream["bonds"]["indexB"])
                ) == [(0, 2)]
                np.testing.assert_allclose(
                    puw.get_value(
                        msm.get(child.molsys, coordinates=True), to_unit="nm"
                    ),
                    [coordinates],
                )
                work = child.addons.pharmacophoremt
                displayed = {"structure_index": 0, "chemical_state": alternate}
                assert (
                    work.screening._pose_evidence_view(
                        displayed, work._frame_source_identity()
                    )
                    is child
                )
                with pytest.raises(ValueError, match="different chemical state"):
                    work.screening._pose_evidence_view(
                        {**displayed, "chemical_state": "reference"},
                        work._frame_source_identity(),
                    )
        assert view.chemical_state_index == 0
        assert view.shapes.tags() == ["caller"]
        assert list(msm.get(source, structure_chemical_state_index=True)) == [
            0,
            alternate,
        ]
        assert msm.get(source, reference_chemical_state_index=True) == 0


def test_studio_conformer_fit_opens_the_original_frame_of_the_selected_result():
    import molsysmt as msm

    from phmt_test_support.absence_inputs import COORDINATES, moved, reference

    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    source, query = reference()
    candidate = moved(source)
    first = puw.get_value(msm.get(candidate, coordinates=True), to_unit="nm")
    second = first + [0.4, -0.2, 0.3]
    candidate.structures.append(coordinates=puw.quantity(second, "nm"))
    with msm.view(candidate, viewer="MolSysViewer") as view:
        workspace = view.addons.pharmacophoremt
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        replies = []
        widget.send = replies.append
        widget.on_mount(view)
        payload = {
            "model_id": workspace.models.add(query),
            "selection": "all",
            "chemical_state": "reference",
            "max_trials": 1000,
            "conformer_frames": "1, 0",
        }
        widget.handle_action(
            view, "review_rigid_pose", {**payload, "max_trials": 10_000}
        )
        assert "total candidate trials" in replies[-1]["message"]
        widget.handle_action(view, "review_rigid_pose", payload)
        assert "Prepared structures [1, 0]" in replies[-1]["result"]
        widget.handle_action(view, "confirm_source", {"review": replies[-1]["review"]})
        result = workspace.screening.last_studio_fit()
        assert "2 of 2 structures evaluated" in replies[-1]["result"]
        assert "selected structure 1" in replies[-1]["result"]
        assert result["report"]["best_conformer_index"] == 1
        np.testing.assert_allclose(
            puw.get_value(msm.get(result["original"], coordinates=True), to_unit="nm"),
            second,
        )
        np.testing.assert_allclose(
            puw.get_value(msm.get(result["fitted"], coordinates=True), to_unit="nm"),
            [COORDINATES],
            atol=1e-11,
        )
        widget.on_unmount(view)


@pytest.mark.skipif(sys.platform != "linux", reason="Uses the bounded Linux worker")
def test_prepared_studio_worker_resumes_the_same_saved_job(prepared_run, tmp_path):
    import molsysmt as msm

    from pharmacophoremt_results import ScreeningRunView, canonical_json

    def wait_for_stop(screen, run_id):
        deadline = time.monotonic() + 25
        while (state := screen.prepared_progress(run_id))["active"]:
            if time.monotonic() >= deadline:
                screen.stop_prepared(run_id)
                pytest.fail("The prepared worker exceeded the test deadline.")
            time.sleep(0.1)
        return state

    msa = prepared_run["source"]
    paths = (tmp_path / "placed.h5msm", tmp_path / "displaced.h5msm")
    for path, candidate in zip(
        paths,
        (msa, msm.structure.translate(msa, translation="[2,0,0] nm", in_place=False)),
    ):
        msm.h5msm.write(candidate, str(path), format_version="1.0")
    records = [
        {**mapping, "path": path}
        for mapping, path in zip(prepared_run["mappings"], paths)
    ]
    directory = tmp_path / "studio-run"
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        ph = view.addons.pharmacophoremt
        native = ph.models.open(prepared_run["query_path"], show=False)
        plan = ph.screening.plan_prepared(
            native,
            compatibility=prepared_run["compatibility"],
            evaluation_options={"selection": [0, 1, 2]},
        )
        run_id = ph.screening.attach_prepared(
            directory,
            plan=plan,
            records=records,
            name="Analytical two poses",
            local_execution=True,
        )
        for path in paths:
            path.unlink()
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        sent = []
        widget.send = sent.append
        widget.on_mount(view)
        payload = {"prepared_id": run_id}
        widget.handle_action(view, "start_prepared", payload)
        assert sent[-1]["prepared_start_id"] == run_id
        assert "Review the prepared run" in sent[-1]["prepared_start_status"]
        widget.handle_action(view, "review_prepared", payload)
        assert plan.describe()["query"]["sha256"] in sent[-1]["prepared_plan"]
        assert not (directory / "results.sqlite3").exists()
        widget.handle_action(
            view,
            "start_prepared",
            {
                **payload,
                "max_confirmations": 33,
                "prepared_review": sent[-1]["prepared_review"],
            },
        )
        assert sent[-1]["prepared_start_id"] == run_id
        assert "Confirm between 1 and 32" in sent[-1]["prepared_start_status"]
        assert "Review the plan again" in sent[-1]["prepared_start_status"]
        assert not (directory / "results.sqlite3").exists()
        widget.handle_action(view, "review_prepared", payload)
        widget.handle_action(
            view,
            "start_prepared",
            {
                **payload,
                "max_confirmations": 1,
                "prepared_review": sent[-1]["prepared_review"],
            },
        )
        assert sent[-1]["prepared_state"]["active"]
        with pytest.raises(RuntimeError, match="active"):
            ph.screening.start_prepared(run_id)
        with pytest.raises(RuntimeError, match="writer to close"):
            ph.screening.inspect_prepared(run_id)
        blocked_export = tmp_path / "still-running.jsonl"
        widget.handle_action(
            view, "export_prepared", {**payload, "path": str(blocked_export)}
        )
        assert "writer to close" in sent[-1]["prepared_export_status"]
        assert not blocked_export.exists()
        widget.on_unmount(view)
        first = wait_for_stop(ph.screening, run_id)
        assert first["phase"] == "stopped"
        assert first["confirmed"]["committed_work"] == 1
        assert len(first["worker_limits"]["affinity"]) == 1
        assert first["worker_limits"]["address_space_bytes"] <= 2 * 1024**3
        assert first["worker_limits"]["file_bytes"] <= 128 * 1024**2

    with molsysviewer.View() as fresh:
        screen = fresh.addons.pharmacophoremt.screening
        receiver = fresh.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        received = []
        receiver.send = received.append
        receiver.handle_action(fresh, "open_prepared", {"path": ""})
        assert "prepared run folder" in received[-1]["prepared_open_status"]
        receiver.handle_action(fresh, "open_prepared", {"path": str(directory)})
        assert received[-1]["selected_prepared"] == run_id
        assert not screen.review_prepared(run_id)["local_execution"]
        receiver.handle_action(
            fresh, "open_prepared", {"path": str(directory), "local_execution": True}
        )
        assert received[-1]["prepared_state"]["run_id"] == run_id
        assert (
            screen.inspect_prepared(run_id)["progress"]["counts"]["pending_work"] == 1
        )
        partial = tmp_path / "partial.jsonl"
        receiver.handle_action(
            fresh, "export_prepared", {**payload, "path": str(partial)}
        )
        receipt_text = received[-1]["prepared_export"]
        receipt = json.loads(receipt_text)
        assert receipt_text == canonical_json(receipt) + "\n"
        assert (
            receipt["configuration_sha256"]
            == sha256(
                canonical_json(receipt["configuration"]).encode("utf-8")
            ).hexdigest()
        )
        assert receipt["configuration"]["run_id"] == run_id
        assert receipt["exported_records"] == receipt["pending_work"] == 1
        assert [
            json.loads(row)["work_key"] for row in partial.read_text().splitlines()
        ] == ["work:0"]
        screen.start_prepared(run_id)
        screen.stop_prepared(run_id)
        stopped = wait_for_stop(screen, run_id)
        assert stopped["phase"] == "stopped"
        assert stopped["confirmed"]["committed_work"] == 1
        screen.start_prepared(run_id)
        completed = wait_for_stop(screen, run_id)
        assert completed["phase"] == "complete"
        assert completed["confirmed"]["pending_work"] == 0
        saved = screen.inspect_prepared(run_id)
        assert [row["ranking_score"] for row in saved["first_outcomes"]] == [1.0, 0.0]
        placed = screen.inspect_saved_poses(saved["attachment_id"], "work:1")
        assert placed["work"]["outcome"]["ranking_score"] == 0.0
        assert placed["original"] is not None and placed["fitted"] is None
        with ScreeningRunView.open(directory / "results.sqlite3") as reader:
            assert reader.progress()["attempts"]["committed"] == 2
            direct = reader.to_csv(tmp_path / "native.csv")
        final = screen.export_prepared(
            run_id, tmp_path / "final.csv", file_format="csv"
        )
        assert final["sha256"] == direct["sha256"]
        assert final["pending_work"] == 0


def test_reopening_a_ranked_rigid_pose_uses_exact_snapshot_and_saved_fit(
    prepared_run, tmp_path, monkeypatch
):
    import molsysmt as msm

    from pharmacophoremt import io, screening
    from pharmacophoremt_results import canonical_json
    from tests.test_seeded_scoring import ionic_case

    reference, query = ionic_case()
    query.name = "Saved ionic query"
    io.to_json(query, str(prepared_run["query_path"]))
    translated = msm.structure.translate(
        reference, translation="[2,1,3] nm", in_place=False
    )
    source = tmp_path / "prepared.h5msm"
    msm.h5msm.write(translated, str(source), format_version="1.0")
    plan = screening.build_prepared_run_plan(
        prepared_run["query_path"],
        compatibility=prepared_run["compatibility"],
        screening_method="rigid",
        score_method="seeded_hit",
        constructor_options={"search_method": "seeded_hit"},
    )
    mapping, second = prepared_run["mappings"]
    directory = tmp_path / "rigid"
    job = screening.LocalPreparedScreeningRun(
        directory,
        plan=plan,
        records=[dict(row, path=source) for row in (mapping, second)],
        local_execution=True,
    )
    captured = source.read_bytes()
    source.unlink()
    with pytest.raises(ValueError, match="Confirm between 1 and 32"):
        job.start(max_confirmations=33, skip_digestion=True)
    assert not job.result_path.exists()
    job.start(skip_digestion=True)
    deadline = time.monotonic() + 25
    while (progress := job.progress())["active"]:
        if time.monotonic() >= deadline:
            job.stop()
            pytest.fail("The prepared worker exceeded the test deadline.")
        time.sleep(0.1)
    assert progress["phase"] == "complete", progress

    def forbidden(*args, **kwargs):
        pytest.fail("Inspecting persisted evidence must not rerun rigid screening.")

    monkeypatch.setattr(screening.RigidPoseSearch, "evaluate", forbidden)
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        addon = view.addons.pharmacophoremt
        assert addon.screening.attach_prepared(directory) == job.id
        attachment = addon.screening.inspect_prepared(job.id)["attachment_id"]
        ranked = addon.screening.rank_saved_work(
            attachment, score_method="seeded_hit@1"
        )
        assert [row["outcome"]["work_key"] for row in ranked["records"]] == [
            mapping["work_key"],
            second["work_key"],
        ]
        assert all(row["outcome"]["ranking_score"] == 1 for row in ranked["records"])
        inspection = addon.screening.inspect_saved_poses(attachment, second["work_key"])
        assert (
            inspection["work"]["work_item"]["occurrence_key"]
            == second["occurrence_key"]
        )
        assert inspection["query"].name == query.name
        assert inspection["snapshot"] == {
            "bytes": len(captured),
            "sha256": sha256(captured).hexdigest(),
        }
        assert inspection["pose_errors"] == {}
        for pose, exact in (("original", translated), ("fitted", reference)):
            coords = msm.get(inspection[pose], coordinates=True)
            np.testing.assert_allclose(
                puw.get_value(coords, to_unit="nm"),
                puw.get_value(msm.get(exact, coordinates=True), to_unit="nm"),
                atol=1e-12,
            )

        recipe, captured_poses = addon.recipes.capture_saved(
            attachment,
            "poses",
            options={"work_key": second["work_key"], "pose": "fitted"},
        )
        assert captured_poses["work"] == inspection["work"]
        assert recipe["prepared"]["snapshot"] == inspection["snapshot"]
        relocated = tmp_path / "relocated-rigid"
        copytree(directory, relocated)
        comparison_id = addon.screening.inspect_saved(relocated / "results.sqlite3")[
            "attachment_id"
        ]
        pairs = [
            {"work_key": row["work_key"], "input_index": index}
            for index, row in enumerate((mapping, second))
        ]
        widget = view.addons.resolve_panel_widget("pharmacophoremt", "pharmacophore")
        messages = []
        widget.send = messages.append
        widget.on_mount(view)
        widget.handle_action(
            view,
            "compare_saved",
            {
                "baseline_id": attachment,
                "comparison_id": comparison_id,
                "score_method": "seeded_hit",
                "cohort_text": json.dumps(
                    {
                        "cohort": [
                            {"input_index": 0, "label": 1},
                            {"input_index": 1, "label": 0},
                        ],
                        "baseline": {"input_mapping": pairs},
                        "comparison": {"input_mapping": pairs},
                    }
                ),
            },
        )
        paired_recipe = messages[-1]["saved_comparison_recipe"]
        sample = {
            "compared_token": messages[-1]["saved_comparison_samples"]["token"],
            "input_index": "1",
        }
        baseline = {**sample, "arm": "baseline"}
        widget.handle_action(view, "inspect_compared_work", baseline)
        assert messages[-1]["compared_pose_views"]["poses"] == ["original", "fitted"]
        widget.handle_action(
            view, "prepare_compared_pose", {**baseline, "pose": "fitted"}
        )
        host = view.addons.manager.presentations
        handle = messages[-1]["compared_pose_views"]["handles"]["fitted"]
        fitted = host.get(handle).molsys
        np.testing.assert_allclose(
            puw.get_value(msm.get(fitted, coordinates=True), to_unit="nm"),
            puw.get_value(msm.get(reference, coordinates=True), to_unit="nm"),
            atol=1e-12,
        )
        other_side = {**sample, "arm": "comparison"}
        widget.handle_action(view, "inspect_compared_work", other_side)
        assert (
            "No result-bound prepared snapshots" in messages[-1]["compared_work_detail"]
        )
        assert host.records() == []
        widget.handle_action(
            view, "prepare_compared_pose", {**baseline, "pose": "fitted"}
        )
        assert (
            "Inspect this sample on the selected side first"
            in messages[-1]["compared_pose_error"]
        )
        widget.on_unmount(view)
        with molsysviewer.View() as receiver:
            recipes = receiver.addons.pharmacophoremt.recipes
            reopened = recipes.replay(recipe, paths={"prepared": relocated})
            assert reopened["status"] == "replayed"
            assert reopened["result"]["selected_pose"] == "fitted"
            assert reopened["result"]["work"] == inspection["work"]
            np.testing.assert_allclose(
                puw.get_value(
                    msm.get(reopened["result"]["fitted"], coordinates=True),
                    to_unit="nm",
                ),
                puw.get_value(msm.get(reference, coordinates=True), to_unit="nm"),
                atol=1e-12,
            )
            assert receiver.addons.manager.presentations.records() == []
            widget = receiver.addons.resolve_panel_widget(
                "pharmacophoremt", "pharmacophore"
            )
            messages = []
            widget.send = messages.append
            widget.on_mount(receiver)
            paired_paths = {
                "baseline": str(relocated / "results.sqlite3"),
                "comparison": str(job.result_path),
            }
            widget.handle_action(
                receiver,
                "replay_recipe",
                {"text": paired_recipe, "paths": paired_paths},
            )
            selected = {
                "compared_token": messages[-1]["replay_result"]["comparison_samples"][
                    "token"
                ],
                "input_index": "1",
                "arm": "baseline",
            }
            widget.handle_action(receiver, "inspect_compared_work", selected)
            assert messages[-1]["compared_pose_views"]["poses"] == [
                "original",
                "fitted",
            ]
            widget.handle_action(
                receiver, "prepare_compared_pose", {**selected, "pose": "fitted"}
            )
            host = receiver.addons.manager.presentations
            handle = messages[-1]["compared_pose_views"]["handles"]["fitted"]
            np.testing.assert_allclose(
                puw.get_value(
                    msm.get(host.get(handle).molsys, coordinates=True), to_unit="nm"
                ),
                puw.get_value(msm.get(reference, coordinates=True), to_unit="nm"),
                atol=1e-12,
            )
            assert not receiver.addons.pharmacophoremt._saved_runs
            assert receiver.molsys is None
            bare_run = tmp_path / "relocated-results.sqlite3"
            bare_run.write_bytes((relocated / "results.sqlite3").read_bytes())
            widget.handle_action(
                receiver,
                "replay_recipe",
                {
                    "text": paired_recipe,
                    "paths": {**paired_paths, "baseline": str(bare_run)},
                },
            )
            assert host.records() == []
            selected["compared_token"] = messages[-1]["replay_result"][
                "comparison_samples"
            ]["token"]
            widget.handle_action(receiver, "inspect_compared_work", selected)
            assert "Score 1 · seeded_hit@1" in messages[-1]["compared_work_detail"]
            assert (
                "prepared run folder could not be verified"
                in messages[-1]["compared_work_detail"]
            )
            assert "compared_pose_views" not in messages[-1]
            widget.handle_action(
                receiver,
                "replay_recipe",
                {"text": paired_recipe, "paths": paired_paths},
            )
            selected["compared_token"] = messages[-1]["replay_result"][
                "comparison_samples"
            ]["token"]
            request = relocated / "request.json"
            original_request = request.read_bytes()
            request.write_text("[]")
            widget.handle_action(receiver, "inspect_compared_work", selected)
            assert "Score 1 · seeded_hit@1" in messages[-1]["compared_work_detail"]
            assert (
                "Unsupported local prepared-run request"
                in messages[-1]["compared_work_detail"]
            )
            assert "compared_pose_views" not in messages[-1]
            request.write_bytes(original_request)
            snapshot = relocated / "inputs" / "001.h5msm"
            original_snapshot = snapshot.read_bytes()
            snapshot.write_bytes(b"changed")
            widget.handle_action(receiver, "inspect_compared_work", selected)
            assert "Score 1 · seeded_hit@1" in messages[-1]["compared_work_detail"]
            assert "snapshot changed" in messages[-1]["compared_work_detail"]
            assert "compared_pose_views" not in messages[-1]
            snapshot.write_bytes(original_snapshot)
            widget.handle_action(
                receiver,
                "replay_recipe",
                {
                    "text": json.dumps(recipe),
                    "paths": {"prepared": str(relocated)},
                    "replay_request": 2,
                },
            )
            receipt = messages[-1]["replay_result"]
            assert receipt["pose_views"]["preferred"] == "fitted"
            widget.handle_action(
                receiver,
                "prepare_replayed_pose",
                {
                    "replay_token": receipt["token"],
                    "pose": "fitted",
                    "replay_request": 2,
                },
            )
            handles = messages[-1]["replay_pose_views"]["handles"]
            host = receiver.addons.manager.presentations
            assert host.get(handles["fitted"]).molsys.get_n_atoms() == 3
            rank_recipe, _ = addon.recipes.capture_saved(
                attachment, "rank", options={"score_method": "seeded_hit@1"}
            )
            widget.handle_action(
                receiver,
                "replay_recipe",
                {
                    "text": json.dumps(rank_recipe),
                    "paths": {"run": paired_paths["baseline"]},
                },
            )
            assert host.records() == []
            receipt = messages[-1]["replay_result"]
            assert [row["work_key"] for row in receipt["ranking"]["records"]] == [
                mapping["work_key"],
                second["work_key"],
            ]
            selection = {
                "replay_token": receipt["token"],
                "work_key": second["work_key"],
            }
            widget.handle_action(receiver, "inspect_replayed_ranked_work", selection)
            assert messages[-1]["replay_pose_views"]["poses"] == ["original", "fitted"]
            widget.handle_action(
                receiver, "prepare_replayed_pose", {**selection, "pose": "fitted"}
            )
            handle = messages[-1]["replay_pose_views"]["handles"]["fitted"]
            np.testing.assert_allclose(
                puw.get_value(
                    msm.get(host.get(handle).molsys, coordinates=True), to_unit="nm"
                ),
                puw.get_value(msm.get(reference, coordinates=True), to_unit="nm"),
                atol=1e-12,
            )
            downloaded = messages[-1]["replay_rank_recipe"]
            assert downloaded["options"] == {
                "pose": "fitted",
                "work_key": second["work_key"],
            }
            assert downloaded["prepared"]["file"] == relocated.name
            restored = recipes.replay(downloaded, base_dir=relocated.parent)
            assert restored["result"]["work"] == inspection["work"]
            widget.handle_action(
                receiver,
                "inspect_replayed_ranked_work",
                {**selection, "work_key": mapping["work_key"]},
            )
            assert host.records() == []
            widget.handle_action(
                receiver, "prepare_replayed_pose", {**selection, "pose": "fitted"}
            )
            assert "Inspect this replayed work item" in messages[-1]["replay_status"]
            assert not receiver.addons.pharmacophoremt._saved_runs
            widget.on_unmount(receiver)
            assert host.records() == []
            (relocated / "inputs" / "001.h5msm").write_bytes(b"changed")
            refused = recipes.replay(recipe, paths={"prepared": relocated})
            assert refused["assets"][-1]["role"] == "snapshot"
            assert "snapshot changed" in refused["assets"][-1]["detail"]
            assert refused["status"] == "unresolved" and refused["result"] is None

        snapshot = directory / "inputs" / "001.h5msm"
        snapshot.unlink()
        missing = addon.screening.inspect_saved_poses(attachment, second["work_key"])
        assert missing["original"] is None
        assert missing["work"]["outcome"] == inspection["work"]["outcome"]
        snapshot.write_bytes(b"different")
        changed = addon.screening.inspect_saved_poses(attachment, second["work_key"])
        assert changed["original"] is None and changed["fitted"] is None
        assert "snapshot changed" in changed["pose_errors"]["original"]
        assert changed["work"]["outcome"] == inspection["work"]["outcome"]
        request_file = directory / "request.json"
        request = json.loads(request_file.read_bytes())
        request["inputs"][1]["sha256"] = sha256(snapshot.read_bytes()).hexdigest()
        request_file.write_text(canonical_json(request))
        with pytest.raises(ValueError, match="captured run identity"):
            screening.LocalPreparedScreeningRun(directory)
        request.pop("run_id")
        request["run_id"] = (
            "local:" + sha256(canonical_json(request).encode()).hexdigest()
        )
        request_file.write_text(canonical_json(request))
        with pytest.raises(ValueError, match="different|does not belong"):
            with screening.LocalPreparedScreeningRun(directory).open_results():
                pytest.fail("A rewritten request cannot claim the original database.")

        file_only = addon.screening.inspect_saved(job.result_path)["attachment_id"]
        unavailable = addon.screening.inspect_saved_poses(
            file_only, mapping["work_key"]
        )
        assert "No result-bound" in unavailable["pose_errors"]["original"]
        assert unavailable["work"]["outcome"]["ranking_score"] == 1


def test_older_prepared_run_still_opens_and_ranks_without_geometry_binding(
    prepared_run, tmp_path
):
    import molsysmt as msm

    from pharmacophoremt import screening
    from pharmacophoremt_results import canonical_json

    original = prepared_run["source"]
    path = tmp_path / "legacy.h5msm"
    msm.h5msm.write(original, str(path), format_version="1.0")
    directory = tmp_path / "legacy"
    screening.LocalPreparedScreeningRun(
        directory,
        plan=prepared_run["plan"],
        records=[dict(row, path=path) for row in prepared_run["mappings"]],
    )
    request_file = directory / "request.json"
    request = json.loads(request_file.read_bytes())
    request.pop("nonce")
    request.update(version=1, run_id="abcdef0123456789abcdef0123456789")
    request_file.write_text(canonical_json(request))
    job = screening.LocalPreparedScreeningRun(directory)
    with screening.PreparedScreeningRun.create(
        job.result_path,
        plan=job.plan,
        manifest_path=directory / "manifest.jsonl",
        run_id=job.id,
    ) as writer:
        list(
            writer.resume(
                [
                    screening.PreparedInput(molecular_system=original, **row)
                    for row in prepared_run["mappings"]
                ]
            )
        )
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        screen = view.addons.pharmacophoremt.screening
        screen.attach_prepared(directory)
        attachment = screen.inspect_prepared(job.id)["attachment_id"]
        inspection = screen.inspect_saved_poses(attachment, "work:0")
        assert inspection["work"]["outcome"]["ranking_score"] == 1
        assert inspection["original"] is None
        assert "older run" in inspection["pose_errors"]["original"]
        assert (
            len(
                screen.rank_saved_work(
                    attachment, score_method="checked_pose_coverage@1"
                )["records"]
            )
            == 2
        )


def test_studio_receives_the_ordered_pubchem3d_pilot_from_a_moved_capsule(tmp_path):
    from phmt_test_support.absence_inputs import reference

    _, query = reference()
    capsule = tmp_path / "received"
    rows = []
    files = []
    for cid, conformer in (
        (1983, "000007BF00000001"),
        (2244, "000008C400000001"),
        (2519, "000009D700000001"),
    ):
        # These bytes test receipt admission without molecular parsing.
        snapshot = capsule / f"cid-{cid}" / "prepared.h5msm"
        snapshot.parent.mkdir(parents=True)
        contents = str(cid).encode()
        snapshot.write_bytes(contents)
        files.append(snapshot)
        rows.append(
            {
                "cid": cid,
                "conformer_id": conformer,
                "path": f"/old-checkout/cid-{cid}/prepared.h5msm",
                "sha256": sha256(contents).hexdigest(),
                "bytes": len(contents),
                "source_sdf": {"sha256": "a" * 64, "bytes": 100},
            }
        )
    manifest = capsule / "snapshot-manifest.json"
    header = {
        "schema": "pharmacophoremt.pubchem3d-prepared-snapshots@1",
        "plan_sha256": "c3d5cf966de3538c9cd9c2864b6ddba96e2c60d0fe2214c926794bab5054b9df",
    }
    directory = tmp_path / "screening"
    molsysviewer.addons.register(get_addon(), lifecycle=lifecycle)
    with molsysviewer.View() as view:
        screen = view.addons.pharmacophoremt.screening
        manifest.write_text(json.dumps({**header, "records": rows[:-1]}))
        with pytest.raises(ValueError, match="all three"):
            screen.attach_pubchem3d_pilot(directory, manifest, query)
        manifest.write_text(json.dumps({**header, "records": rows[::-1]}))
        with pytest.raises(ValueError, match="order changed"):
            screen.attach_pubchem3d_pilot(directory, manifest, query)
        manifest.write_text(json.dumps({**header, "records": rows}))
        with pytest.raises(ValueError, match="trials per conformer"):
            screen.attach_pubchem3d_pilot(directory, manifest, query, max_trials=10_001)
        files[1].write_bytes(b"changed")
        with pytest.raises(ValueError, match="identity changed"):
            screen.attach_pubchem3d_pilot(directory, manifest, query)
        assert not directory.exists()
        files[1].write_bytes(b"2244")
        run_id = screen.attach_pubchem3d_pilot(directory, manifest, query)
        plan = screen.review_prepared(run_id)
        execution = plan["context"]["execution"]
        assert execution["screening_method"] == "rigid"
        assert execution["constructor_options"]["max_trials"] == 10_000
        assert execution["score_method"] == "seeded_hit"
        assert [row["source_key"] for row in plan["work_items"]] == [
            f"PubChemCID:{row['cid']}" for row in rows
        ]
        source = plan["context"]["compatibility"]["prepared_snapshot"]
        assert source["manifest_sha256"] == sha256(manifest.read_bytes()).hexdigest()
        assert source["records"][1]["source_sdf"] == rows[1]["source_sdf"]
        assert source["records"][1]["prepared_h5msm"]["sha256"] == rows[1]["sha256"]
