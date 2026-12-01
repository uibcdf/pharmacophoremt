"""View-scoped operations shared by Python and the PharmacophoreMT panel."""

from collections.abc import Callable
from contextlib import ExitStack, closing, contextmanager
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
from inspect import signature
from itertools import islice
from math import isfinite
from numbers import Real
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from weakref import ref

import molsysmt as msm
import numpy as np
from argdigest import DigestConfig, FunctionContract, arg_digest

from pharmacophoremt import Pharmacophore, io, modeler, screening, validation
from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.argument import _contracts
from pharmacophoremt._private.binding_site import _read_binding_site
from pharmacophoremt.comparison import compare_pharmacophores
from pharmacophoremt.interaction_site import InteractionSite
from pharmacophoremt.interaction_site.shape import (
    Cylinder,
    Disk,
    GaussianKernel,
    Point,
    Sphere,
    SphereAndVector,
)
from pharmacophoremt_results import ScreeningRunView

from .payloads import interaction_site_record, pharmacophore_payload
from .project import Project, _exact_run
from .recipes import Recipes, _check_rank_plot_limit, _ranking_presentation
from .render import (
    DEFAULT_SITE_ALPHA,
    _draw_overlay,
    _live_shape,
    _live_tag,
    _remove_records,
    _require_unambiguous_overlay,
)
from .runtime import ensure_runtime

_METHODS = {
    "Scene": (
        "show",
        "add_sites",
        "show_features",
        "focus_site",
        "show_site_centers",
        "clear_site_centers",
        "last_picked_site",
        "prepare_pose",
        "prepare_frame_scores",
        "remove",
        "set_visible",
    ),
    "Models": (
        "add",
        "get",
        "describe",
        "import_binding_site",
        "open",
        "save",
        "import_json",
        "export_json",
        "add_site",
        "place_site",
        "edit",
        "compare",
        "last_panel_comparison",
    ),
    "Modeler": (
        "from_ligand",
        "from_ligands",
        "get_features",
        "from_receptor",
        "from_complex",
        "inspect_source",
        "build",
    ),
    "Screening": (
        "evaluate",
        "evaluate_poses",
        "last_studio_fit",
        "last_panel_evaluation",
        "select_last_panel_evaluation_atoms",
        "select_scored_structure_atoms",
        "plot_frame_scores",
        "score_frames",
        "frame_score_report",
        "clear_frame_scores",
        "inspect_saved",
        "page_saved_work",
        "rank_saved_work",
        "plot_saved_work",
        "inspect_saved_work",
        "inspect_saved_poses",
        "compare_saved",
        "plan_prepared",
        "attach_prepared",
        "attach_pubchem3d_pilot",
        "review_prepared",
        "start_prepared",
        "stop_prepared",
        "prepared_progress",
        "inspect_prepared",
        "export_prepared",
    ),
    "Validation": (
        "capture_ligands",
        "retrospective",
        "leave_one_out",
        "last_panel_report",
        "inspect_last_retrospective_ligand",
        "select_last_retrospective_ligand",
        "plot_last_retrospective_scores",
        "inspect_last_leave_one_out_round",
        "select_last_leave_one_out_ligand",
        "export_panel_evidence",
        "open_panel_evidence",
        "plot_last_leave_one_out_rounds",
    ),
}
_PLACED_EVIDENCE_FIELDS = {
    "assignments": "assignments",
    "missing": "missing_essential_sites",
    "clashes": "excluded_volume_clashes",
}


@dataclass
class _StructureScores:
    source_identity: tuple
    report: dict
    query: Pharmacophore
    model_id: str | None
    run_id: str

    def evidence_token(self, structure_index):
        return f"{self.run_id}:{structure_index}"


CONTRACTS = [
    FunctionContract(caller=f"{__name__}.{cls}.{name}", admits="signature")
    for cls, names in _METHODS.items()
    for name in names
]
_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
_SHAPES = {
    "point": Point,
    "sphere": Sphere,
    "sphere and vector": SphereAndVector,
    "disk": Disk,
    "cylinder": Cylinder,
    "gaussian kernel": GaussianKernel,
}
_CONSENSUS = {
    "aligned": modeler.from_aligned_ligands,
    "aligned_cliques": modeler.from_aligned_ligand_cliques,
    "rigid": modeler.from_rigid_ligands,
}
_EVALUATORS = {
    "placed": screening.PoseEvaluator,
    "rigid": screening.RigidPoseSearch,
    "conformers": screening.ConformerScreening,
}


def _manual_site(geometry, features, parameters, anchor=None):
    if geometry not in _SHAPES:
        raise ValueError(f"Unsupported site geometry {geometry!r}.")
    return InteractionSite(
        _SHAPES[geometry](**parameters),
        features,
        metadata={"origin": "manual", "anchor": anchor},
    )


def _saved_pose_label(inspection):
    work = inspection["work"]["work_item"]
    structure_index = inspection["report"]["structure_index"]
    return (
        f"{work['work_key']} · {work['occurrence_key']} · structure {structure_index}"
    )


def _result_plot_service(view):
    plots = getattr(view.addons.manager, "result_plots", None)
    if plots is None:
        raise RuntimeError("This MolSysViewer version has no floating result plots.")
    return plots


def _loo_round_label(input_index, structure_index):
    return f"Held-out ligand {input_index + 1} · source structure {structure_index}"


def _ligand_selections(source, selections, frame, state):
    if not isinstance(selections, (list, tuple)) or len(selections) < 2:
        raise ValueError(
            "Provide a separate selection for each of at least two ligands."
        )
    resolved = []
    used = set()
    for number, selection in enumerate(selections, 1):
        atoms = [
            int(atom)
            for atom in msm.select(
                source,
                selection=selection,
                structure_indices=[frame],
                chemical_state=state,
            )
        ]
        if not atoms:
            raise ValueError(f"Ligand {number} selects no atoms.")
        if used.intersection(atoms):
            raise ValueError(f"Ligand {number} overlaps another ligand selection.")
        used.update(atoms)
        resolved.append(atoms)
    return resolved


def _resolve_chemical_state(system, policy, structure_index):
    if policy in (None, "reference"):
        return msm.get(system, reference_chemical_state_index=True)
    if policy == "structure":
        return msm.get(
            system,
            structure_indices=[structure_index],
            structure_chemical_state_index=True,
        )[0]
    return policy


def _capture_poses(source, query, report):
    result = {
        "report": report,
        "query": query,
        "original": None,
        "fitted": None,
        "pose_errors": {},
    }
    if report.get("structure_index") is None or not report.get("selected_atom_indices"):
        return result
    frame = report["structure_index"]
    atoms = report["selected_atom_indices"]
    # Native MolSys extraction retains ascending source atom order.
    try:
        original = msm.extract(
            source,
            selection=sorted(atoms),
            structure_indices=[frame],
            to_form="molsysmt.MolSys",
        )
    except Exception as error:
        result["pose_errors"]["original"] = str(error)
        return result
    result["original"] = original
    alignment = report.get("alignment")
    if alignment is None:
        return result

    try:
        if (
            alignment["structure_index"] != frame
            or alignment["selected_atom_indices"] != atoms
        ):
            raise ValueError(
                "Fitted pose and evaluation refer to different source axes."
            )
        fitted = puw.QuantityRecord.from_dict(
            alignment["aligned_atom_coordinates"]
        ).to_quantity(unit="nm", dimensionality={"[L]": 1})
        values = np.asarray(puw.get_value(fitted, to_unit="nm"))
        if values.shape != (1, len(atoms), 3) or not np.isfinite(values).all():
            raise ValueError(
                "The fitted pose does not contain one finite XYZ row per selected atom."
            )
        fitted_system = msm.copy(original)
        msm.set(
            fitted_system,
            coordinates=puw.quantity(values[:, np.argsort(atoms), :], "nm"),
        )
        result["fitted"] = fitted_system
    except Exception as error:
        result["pose_errors"]["fitted"] = str(error)
    return result


class PharmacophoreWorkspace:
    """Operations and model revisions for one MolSysViewer view."""

    def __init__(self, view):
        self._view_ref = ref(view)
        self._models = {}
        self._opened = {}
        self._binding_site_reports = {}
        self._overlays = {}
        self._saved_runs = {}
        self._prepared_runs = {}
        self._last_studio_fit = None
        self._last_panel_evaluation = None
        self._last_panel_evaluation_scope = None
        self._last_panel_validation = None
        self._last_panel_validation_scope = None
        self._last_panel_model_comparison = None
        self._frame_scores = None
        self._frame_score_tag = f"pharmacophoremt:frame-scores:{uuid4().hex}"
        self._panel_scope = uuid4().hex
        self._panels = set()
        self.scene = Scene(self)
        self.models = Models(self)
        self.modeler = Modeler(self)
        self.screening = Screening(self)
        self.validation = Validation(self)
        self.project = Project(self)
        self.recipes = Recipes(self)

    def _view(self):
        view = self._view_ref()
        if view is None or view.closed:
            raise RuntimeError("The MolSysViewer view is closed.")
        return view

    def _notify(self):
        for panel in tuple(self._panels):
            panel._refresh_workspace(self)

    def _model(self, value):
        if isinstance(value, str):
            return self._models[value]
        if isinstance(value, Pharmacophore):
            return value
        raise TypeError("Supply a Pharmacophore or a registered model ID.")

    def _read(
        self, callback, molecular_system, selection, structure_index, chemical_state
    ):
        view = self._view()
        if molecular_system is not None:
            frame = 0 if structure_index is None else structure_index
            return callback(molecular_system, selection, frame, chemical_state)
        edits = view.addons.manager.system_edits

        def read(source):
            status = edits.get_status()
            if status["state"] != "synchronized":
                raise RuntimeError(
                    "Reconcile the molecular scene before using its system."
                )
            frame = (
                view.current_structure_index
                if structure_index is None
                else structure_index
            )
            if selection is None:
                active = view.active_selection
                if active is None or not active.atom_indices:
                    raise ValueError(
                        "Supply a selection or select ligand atoms in the view."
                    )
                return callback(source, active.atom_indices, frame, chemical_state)
            return callback(source, selection, frame, chemical_state)

        return edits.read(read)

    def _source_key(self):
        view = self._view()
        status = view.addons.manager.system_edits.get_status()
        active = view.active_selection
        indices = tuple(active.atom_indices) if active is not None else ()
        return (
            id(view.molsys),
            status["target_revision"],
            view.current_structure_index,
            indices,
        )

    def _frame_source_identity(self):
        view = self._view()
        status = view.addons.manager.system_edits.get_status()
        return id(view.molsys), status["target_revision"], status["state"]

    def _clear(self):
        view = self._view_ref()
        self.scene._release_site_centers(view)
        if view is None or view.closed:
            self._overlays.clear()
            self._last_studio_fit = None
            self._frame_scores = None
            return
        self.screening.clear_frame_scores()
        for overlay in self._overlays.values():
            _remove_records(view, overlay["records"])
        self._overlays.clear()
        _remove_records(view, ensure_runtime(view).pending_cleanup)
        self._notify()


class Scene:
    """Project native objects and manage the overlays this addon owns."""

    def __init__(self, workspace):
        self._workspace = workspace
        self._site_centers = None

    @staticmethod
    def _supports_site_picking(view):
        return (
            callable(getattr(view.shapes, "resolve", None))
            and callable(getattr(view, "on_click", None))
            and callable(getattr(view, "off_click", None))
            and "site_keys" in signature(view.shapes.add_interaction_sites).parameters
        )

    @arg_digest(config=_CONFIG)
    def show_site_centers(self, model_id, *, skip_digestion=False):
        """Show one batch of clickable center markers for a registered model.

        Markers use the native site centers in the view's coordinate system,
        with the midpoint for a cylinder. Sites without a center are omitted.
        Displayed marker sizes are visual only. Returns the batch's logical
        shape reference. The last selected site is available through
        ``last_picked_site()``.
        """
        work = self._workspace
        view = work._view()
        if not self._supports_site_picking(view):
            raise RuntimeError("This MolSysViewer version has no keyed site picking.")
        model = work._models[model_id]
        centers = []
        keys = {}
        for index, site in enumerate(model.interaction_sites):
            if site.shape_name == "cylinder":
                start = puw.get_value(site.shape.start, to_unit="nm")
                end = puw.get_value(site.shape.end, to_unit="nm")
                center = (np.asarray(start) + np.asarray(end)) / 2
            else:
                center = site.center
                if center is None:
                    continue
                center = puw.get_value(center, to_unit="nm")
            centers.append(center)
            keys[str(index)] = index
        if not centers:
            raise ValueError("Choose a model with at least one site center.")
        tag = f"phmt-site-centers-{uuid4().hex}"
        with view.attributed_to("pharmacophoremt"):
            shape = view.shapes.add_interaction_sites(
                centers=puw.quantity(centers, "nm"),
                kinds=["site center"] * len(centers),
                radii="0.2 nm",
                alphas=1.0,
                site_keys=list(keys),
                name=f"{model.name or 'Pharmacophore'} site centers",
                tag=tag,
            )
        record = {"layer": shape, "tag": shape.tag, "shape_reference": shape.reference}
        try:
            self._release_site_centers(view)
        except Exception:
            _remove_records(view, [record])
            raise
        self._site_centers = {
            "record": record,
            "model_id": model_id,
            "keys": keys,
            "picked": None,
        }
        view.on_click(self._pick_site_center)
        work._notify()
        return shape.reference

    @arg_digest(config=_CONFIG)
    def clear_site_centers(self, *, skip_digestion=False):
        """Remove the center batch and its click subscription."""
        self._release_site_centers(self._workspace._view())
        self._workspace._notify()

    def _release_site_centers(self, view):
        if self._site_centers is not None:
            if view is not None and not view.closed:
                _remove_records(view, [self._site_centers["record"]])
                view.off_click(self._pick_site_center)
            self._site_centers = None

    def _pick_site_center(self, event):
        state = self._site_centers
        if (
            state is None
            or event.get("pick_status") != "current"
            or event.get("shape_reference") != state["record"]["shape_reference"]
        ):
            return
        work = self._workspace
        key = event.get("entity_ref")
        if not isinstance(key, str) or key not in state["keys"]:
            return
        index = state["keys"][key]
        model = work._models[state["model_id"]]
        state["picked"] = {
            "model_id": state["model_id"],
            "model_name": model.name,
            "site_index": index,
            **interaction_site_record(model.interaction_sites[index]),
        }
        work._notify()

    @arg_digest(config=_CONFIG)
    def last_picked_site(self, *, skip_digestion=False):
        """Return the exact model revision and zero-based site selected by a glyph."""
        return (
            None
            if self._site_centers is None
            else deepcopy(self._site_centers["picked"])
        )

    @arg_digest(config=_CONFIG)
    def show(
        self,
        pharmacophore,
        *,
        name=None,
        alpha=DEFAULT_SITE_ALPHA,
        color_palette="pharmacophoremt",
        fill_aromatic_disks=False,
        skip_digestion=False,
    ):
        """Show a model in its given coordinates and return an overlay ID.

        Fill aromatic Disk sites with the MolSysViewer interaction-site
        renderer when the host supports oriented aromatic glyphs.
        """
        work = self._workspace
        view = work._view()
        model = work._model(pharmacophore)
        key = pharmacophore if isinstance(pharmacophore, str) else uuid4().hex
        previous = work._overlays.get(key)
        if previous is not None:
            _require_unambiguous_overlay(view, previous["records"])
            if name is None:
                name = previous["name"]
        if name is not None and (not isinstance(name, str) or not name.strip()):
            raise ValueError("An overlay name must be a nonempty string.")
        label = name or model.name or "Pharmacophore"
        # Keep a unique host group even when models share their display names.
        records, omitted = _draw_overlay(
            view,
            model,
            alpha,
            f"{label} ({key[:8]})",
            color_palette,
            fill_aromatic_disks=fill_aromatic_disks,
        )
        if previous is not None:
            try:
                _remove_records(view, previous["records"])
            except Exception as exc:
                try:
                    _remove_records(view, records)
                except Exception as cleanup_error:
                    ensure_runtime(view).pending_cleanup.extend(records)
                    exc.add_note(f"Overlay rollback was incomplete: {cleanup_error}")
                raise
        work._overlays[key] = {"name": label, "records": records, "omitted": omitted}
        work._notify()
        return key

    def _show_registered_model(self, model_id):
        work = self._workspace
        view = work._view()
        previous = work._overlays.get(model_id)
        if previous is not None and all(
            _live_tag(view, record) is not None for record in previous["records"]
        ):
            self.set_visible(model_id, True)
        else:
            self.show(model_id)

    @arg_digest(config=_CONFIG)
    def add_sites(
        self, sites, *, name=None, alpha=DEFAULT_SITE_ALPHA, skip_digestion=False
    ):
        """Show independently supplied native sites in their existing coordinates."""
        model = Pharmacophore(name=name)
        for site in sites:
            model.add_interaction_site(site)
        return self.show(model, alpha=alpha)

    @arg_digest(config=_CONFIG)
    def show_features(
        self, inventory, *, radius="0.15 nm", name=None, skip_digestion=False
    ):
        """Project a native reference feature inventory using its declared geometry."""
        model = modeler.from_feature_inventory(inventory, radius=radius, name=name)
        return self.show(model)

    @arg_digest(config=_CONFIG)
    def focus_site(self, overlay_id, site_index, *, skip_digestion=False):
        """Center the MolSysViewer camera on the visible primary shape of a site."""
        if type(site_index) is not int or site_index < 0:
            raise ValueError("Enter a nonnegative overlay site index.")
        work = self._workspace
        view = work._view()
        records = work._overlays[overlay_id]["records"]
        _require_unambiguous_overlay(view, records, site_index=site_index)
        for record in records:
            if record["index"] != site_index or record["profile"] == "direction marker":
                continue
            shape = _live_shape(view, record)
            if shape is not None and shape.info()["visible"]:
                shape.focus()
                return
        raise ValueError("Show this site before focusing it.")

    @arg_digest(config=_CONFIG)
    def prepare_pose(
        self, inspection, *, pose="original", title=None, skip_digestion=False
    ):
        """Prepare an independent view of a captured pose, query and evaluated state."""
        from molsysviewer import new_view

        if pose not in {"original", "fitted"}:
            raise ValueError("Choose the original or fitted pose.")
        molecular_system = inspection[pose]
        if molecular_system is None:
            raise ValueError(f"This result has no {pose} pose to display.")
        options = {}
        policy = (inspection.get("report") or {}).get("chemical_state")
        if policy not in (None, "reference"):
            reference = _resolve_chemical_state(molecular_system, "reference", 0)
            evaluated = _resolve_chemical_state(molecular_system, policy, 0)
            if evaluated != reference:
                if "chemical_state" not in signature(new_view).parameters:
                    raise ValueError(
                        f"This pose used chemical state {evaluated}. "
                        "Use a MolSysViewer version with explicit chemical-state projection."
                    )
                options["chemical_state"] = evaluated
        host = self._workspace._view().addons.manager.presentations

        def initialize(child):
            new_view(molecular_system, view=child, **options)
            child.addons.pharmacophoremt.scene.show(inspection["query"])

        return host.prepare(
            initialize, title=title or f"{pose.capitalize()} pharmacophore pose"
        )

    @arg_digest(config=_CONFIG)
    def prepare_frame_scores(self, inspection, *, title=None, skip_digestion=False):
        """Prepare an independent view of structures from a captured scoring recipe.

        The inspection comes from source recipe capture or replay. The child
        uses the retained molecular system, query and report. Presenting
        it uses the host's destinations and leaves the caller's scene intact.
        """
        from molsysviewer import new_view

        source = inspection["trajectory"]
        query = inspection["query"]
        report = deepcopy(inspection["report"])
        if (
            report["query_sha256"]
            != sha256(io.as_json(query).encode("utf-8")).hexdigest()
        ):
            raise ValueError(
                "The query differs from the one used to score the captured structures."
            )
        host = self._workspace._view().addons.manager.presentations

        def initialize(child):
            new_view(source, view=child)
            child.addons.enable("pharmacophoremt")
            child_workspace = child.addons.pharmacophoremt
            model_id = child_workspace.models.add(query)
            child_workspace.scene.show(model_id)
            child_workspace.screening._present_frame_scores(
                report,
                child_workspace._frame_source_identity(),
                child_workspace._model(model_id),
                model_id,
            )

        return host.prepare(
            initialize,
            title=title or f"Scored structures · {report['model_name']}",
        )

    @arg_digest(config=_CONFIG)
    def remove(self, overlay_id, *, skip_digestion=False):
        """Remove the registered graphics while keeping the scientific model."""
        work = self._workspace
        view = work._view()
        overlay = work._overlays.get(overlay_id)
        if overlay is not None:
            _require_unambiguous_overlay(view, overlay["records"])
            _remove_records(view, overlay["records"])
            del work._overlays[overlay_id]
            work._notify()

    @arg_digest(config=_CONFIG)
    def set_visible(
        self, overlay_id, visible, *, site_index=None, skip_digestion=False
    ):
        """Show or hide a registered overlay or one site in its native revision."""
        if not isinstance(visible, bool):
            raise TypeError("Visible must be True or False.")
        work = self._workspace
        view = work._view()
        operation = view.shapes.show if visible else view.shapes.hide
        if site_index is not None and (type(site_index) is not int or site_index < 0):
            raise ValueError("Enter a nonnegative overlay site index.")
        records = work._overlays[overlay_id]["records"]
        _require_unambiguous_overlay(view, records, site_index=site_index)
        tags = [
            tag
            for record in records
            if (site_index is None or record["index"] == site_index)
            and (tag := _live_tag(view, record)) is not None
        ]
        if site_index is not None and not tags:
            raise ValueError("This site has no graphics in the selected overlay.")
        for tag in tags:
            operation(tag)
        work._notify()


class Models:
    """Register, curate and exchange independent native model revisions."""

    def __init__(self, workspace):
        self._workspace = workspace

    @arg_digest(config=_CONFIG)
    def add(self, pharmacophore, *, name=None, skip_digestion=False):
        """Copy the scientific fields into an independent model revision."""
        return self._add_many([pharmacophore], name=name)[0]

    def _add_many(self, pharmacophores, *, name=None):
        work = self._workspace
        work._view()
        revisions = {
            uuid4().hex: modeler.copy_pharmacophore(model, name=name)
            for model in pharmacophores
        }
        work._models.update(revisions)
        work._notify()
        return list(revisions)

    @arg_digest(config=_CONFIG)
    def get(self, model_id, *, skip_digestion=False):
        """Return an independent copy of the registered revision."""
        return modeler.copy_pharmacophore(self._workspace._models[model_id])

    @arg_digest(config=_CONFIG)
    def describe(self, model_id, *, skip_digestion=False):
        """Return an inspection record for the registered revision."""
        model = self._workspace._models[model_id]
        summary = pharmacophore_payload(model)
        if model_id in self._workspace._binding_site_reports:
            summary["binding_site"] = deepcopy(
                self._workspace._binding_site_reports[model_id]
            )
        for site, row in zip(model.interaction_sites, summary["sites"]):
            metadata = site.metadata
            if (
                not isinstance(metadata, dict)
                or type(metadata.get("support_count")) is not int
            ):
                continue
            members = metadata.get("members")
            if isinstance(members, list):
                row["supporting_ligands"] = [
                    member["ligand_id"]
                    for member in members
                    if isinstance(member, dict)
                    and isinstance(member.get("ligand_id"), str)
                ]
        return summary

    @arg_digest(config=_CONFIG)
    def import_binding_site(self, site_json, hypothesis_json, *, skip_digestion=False):
        """Register an exact saved hypothesis and its detached BindingSite evidence.

        BindingMT verifies the association and the supplied hypothesis bytes.
        The saved geometry is available for explicit display. Use a separate
        molecular assessment to establish applicability to a current view.
        """
        work = self._workspace
        work._view()
        model, report = _read_binding_site(site_json, hypothesis_json)
        identity = ("binding-site", report["site"]["content_sha256"])
        key = work._opened.get(identity)
        if key is None:
            key = uuid4().hex
            work._models[key] = modeler.copy_pharmacophore(model)
            work._binding_site_reports[key] = report
            work._opened[identity] = key
            work._notify()
        return key

    @arg_digest(config=_CONFIG)
    def import_json(self, text, *, show=True, skip_digestion=False):
        """Register native JSON. Reopening identical content reuses its revision."""
        if not isinstance(text, str):
            raise TypeError("Native JSON must be text.")
        if not isinstance(show, bool):
            raise TypeError("Show must be True or False.")
        work = self._workspace
        work._view()
        fingerprint = sha256(text.encode("utf-8")).hexdigest()
        key = work._opened.get(fingerprint)
        if key is None:
            key = self.add(io.from_json(text))
            work._opened[fingerprint] = key
        if show:
            work.scene._show_registered_model(key)
        return key

    @arg_digest(config=_CONFIG)
    def export_json(self, model_id, *, skip_digestion=False):
        """Return a revision in the native JSON format."""
        work = self._workspace
        text = io.as_json(work._models[model_id])
        work._opened.setdefault(sha256(text.encode("utf-8")).hexdigest(), model_id)
        return text

    @arg_digest(config=_CONFIG)
    def open(self, file_name, *, show=True, skip_digestion=False):
        """Open native JSON from a path in the Python host."""
        return self.import_json(Path(file_name).read_text(encoding="utf-8"), show=show)

    @arg_digest(config=_CONFIG)
    def save(self, model_id, file_name, *, skip_digestion=False):
        """Write a registered revision as native JSON on the Python host."""
        Path(file_name).write_text(self.export_json(model_id), encoding="utf-8")

    @arg_digest(config=_CONFIG)
    def add_site(
        self,
        geometry,
        features,
        *,
        name=None,
        model_id=None,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        skip_digestion=False,
        **parameters,
    ):
        """Create a new revision with one site in explicit or molecular coordinates."""
        work = self._workspace
        if selection is not None:
            location = "position" if geometry == "point" else "center"
            if geometry == "cylinder" or location in parameters:
                raise ValueError(
                    "Supply either explicit geometry or a molecular center."
                )

            def center(source, resolved, frame, state):
                atoms = msm.select(
                    source,
                    selection=resolved,
                    structure_indices=[frame],
                    chemical_state=state,
                )
                if len(atoms) == 0:
                    raise ValueError("The anchor selection contains no atoms.")
                centers = msm.structure.get_center(
                    source,
                    selection=atoms,
                    structure_indices=[frame],
                    weights=None,
                )
                return centers[0, 0], [int(atom) for atom in atoms], frame

            coordinates, atoms, frame = work._read(
                center, None, selection, structure_index, chemical_state
            )
            parameters[location] = coordinates
            anchor = {
                "atom_indices": atoms,
                "structure_index": frame,
                "chemical_state": chemical_state,
            }
        else:
            anchor = None
        site = _manual_site(geometry, features, parameters, anchor)
        model = (
            Pharmacophore(name=name or "Manual sites")
            if model_id is None
            else self.get(model_id)
        )
        model.add_interaction_site(site)
        return self.add(model, name=name)

    @arg_digest(config=_CONFIG)
    def place_site(
        self,
        geometry,
        features,
        *,
        plane_point,
        plane_normal,
        canvas="primary",
        name=None,
        model_id=None,
        on_commit=None,
        skip_digestion=False,
        **parameters,
    ):
        """Arm a live Viewer gesture that adds a site on confirmation.

        ``plane_point`` requires explicit length units and ``plane_normal`` is
        a nonzero dimensionless vector. ``canvas`` is ``"primary"`` or an open
        ``"popup"``. The picked position supplies the point position, cylinder
        start or site center. Supply the other geometry arguments as for
        ``add_site()``. ``model_id`` identifies the original revision to extend.

        Return the Viewer's draft ID. On confirmation, ``on_commit``, if given,
        receives the new model revision ID. Use the canvas controls or
        ``view.addons.manager.point_placement.cancel(draft_id)`` to cancel.
        """
        work = self._workspace
        placement = getattr(work._view().addons.manager, "point_placement", None)
        if placement is None:
            raise RuntimeError("This MolSysViewer version has no work-plane placement.")
        if model_id is not None:
            if not isinstance(model_id, str):
                raise TypeError("Supply a registered model revision ID.")
            if model_id not in work._models:
                raise KeyError(model_id)
        if name is not None and not isinstance(name, str):
            raise TypeError("Model name must be a string.")
        if on_commit is not None and not callable(on_commit):
            raise TypeError("on_commit must be callable.")
        location = {"point": "position", "cylinder": "start"}.get(geometry, "center")
        if location in parameters:
            raise ValueError(f"The canvas supplies the site {location}.")
        origin = _contracts.digest_center(plane_point)
        parameters = deepcopy(parameters)
        # Check the native feature and geometry options before the user places a point.
        features = _manual_site(
            geometry, features, {**parameters, location: origin}
        ).features

        def commit(event):
            placed = {**parameters, location: event["position"]}
            revision = self.add_site(
                geometry,
                features,
                name=name,
                model_id=model_id,
                **placed,
            )
            if on_commit is not None:
                on_commit(revision)

        return placement.arm(
            "pharmacophoremt",
            plane_point=origin,
            normal=plane_normal,
            callback=commit,
            canvas=canvas,
        )

    @arg_digest(config=_CONFIG)
    def edit(
        self,
        model_id,
        *,
        site_indices="all",
        name=None,
        radius=None,
        sigma=None,
        weight=None,
        essential=None,
        reason=None,
        skip_digestion=False,
    ):
        """Register a curated variant while keeping the original revision."""
        model = modeler.edit_pharmacophore(
            self._workspace._models[model_id],
            site_indices=site_indices,
            name=name,
            radius=radius,
            sigma=sigma,
            weight=weight,
            essential=essential,
            reason=reason,
        )
        return self.add(model)

    @arg_digest(config=_CONFIG)
    def compare(self, reference, candidate, *, skip_digestion=False, **options):
        """Compare two native models or revisions in a common coordinate system."""
        work = self._workspace
        return compare_pharmacophores(
            work._model(reference), work._model(candidate), **options
        )

    @arg_digest(config=_CONFIG)
    def last_panel_comparison(self, *, skip_digestion=False):
        """Return a detached copy of the latest successful panel comparison.

        The result contains `reference_model_id`, `candidate_model_id` and
        the complete native `report`. A view without a comparison returns None.
        """
        work = self._workspace
        work._view()
        result = work._last_panel_model_comparison
        if result is None:
            return None
        return deepcopy(
            {
                "reference_model_id": result["reference_model_id"],
                "candidate_model_id": result["candidate_model_id"],
                "report": result["report"],
            }
        )


class Modeler:
    """Bind native modeling operations to the visible source when requested."""

    def __init__(self, workspace):
        self._workspace = workspace

    @arg_digest(config=_CONFIG)
    def from_ligand(
        self,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        skip_digestion=False,
        **options,
    ):
        """Build the native reference-ligand query from the declared input."""
        return self._run(
            modeler.from_ligand,
            molecular_system,
            selection,
            structure_index,
            chemical_state,
            options,
        )

    @arg_digest(config=_CONFIG)
    def from_ligands(
        self,
        ligands=None,
        *,
        molecular_system=None,
        selections=None,
        structure_index=None,
        chemical_state="reference",
        method="aligned",
        options=None,
        skip_digestion=False,
    ):
        """Build consensus from prepared records or distinct selections in this view.

        For `aligned` and `aligned_cliques`, supply ligands already in a common
        frame. With `selections`, each ligand contributes part of one visible
        structure and chemical state. Pass `molecular_system` to resolve these
        selections against an explicit source. Explicit `ligands` carry their own source,
        structure, selection and state. The chosen native tool owns `options` and
        returns its usual model or report.
        """
        work = self._workspace
        work._view()
        if method not in _CONSENSUS:
            raise ValueError("Choose aligned, aligned_cliques or rigid consensus.")
        builder = _CONSENSUS[method]
        native_options = {} if options is None else options
        if not isinstance(native_options, dict):
            raise TypeError(
                "Consensus options must be a dictionary for the selected method."
            )
        if selections is None:
            if molecular_system is not None:
                raise ValueError(
                    "Supply ligand selections for the explicit molecular system."
                )
            if ligands is None:
                raise ValueError(
                    "Supply prepared ligand records or selections in the view."
                )
            if structure_index is not None or chemical_state != "reference":
                raise ValueError(
                    "Declare the structure index and chemical state on the individual ligand records."
                )
            return builder(ligands, **native_options)
        if ligands is not None:
            raise ValueError(
                "Choose either prepared ligand records or selections in the view."
            )

        def build(source, selected, frame, state):
            records = [
                {
                    "ligand_id": f"ligand-{number}",
                    "molecular_system": source,
                    "selection": atoms,
                    "structure_index": frame,
                    "chemical_state": state,
                }
                for number, atoms in enumerate(
                    _ligand_selections(source, selected, frame, state), 1
                )
            ]
            return builder(records, **native_options)

        return work._read(
            build, molecular_system, selections, structure_index, chemical_state
        )

    @arg_digest(config=_CONFIG)
    def get_features(
        self,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        skip_digestion=False,
        **options,
    ):
        """Return native recognition evidence for the selected source and structure."""
        return self._run(
            modeler.get_features,
            molecular_system,
            selection,
            structure_index,
            chemical_state,
            options,
        )

    @arg_digest(config=_CONFIG)
    def inspect_source(
        self,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        skip_digestion=False,
    ):
        """Inspect stored chemistry for the selected source without preparing it."""
        if molecular_system is not None and selection is None:
            selection = "all"
        return self._workspace._read(
            lambda source, atoms, frame, state: msm.physchem.get_chemical_readiness(
                source,
                selection=atoms,
                structure_indices=[frame],
                chemical_state=state,
            ),
            molecular_system,
            selection,
            structure_index,
            chemical_state,
        )

    @arg_digest(config=_CONFIG)
    def from_receptor(
        self,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        donor_distances,
        aromatic_distances,
        radius,
        max_hypotheses,
        name=None,
        skip_digestion=False,
    ):
        """Enumerate donor and aromatic projections from a prepared region."""
        inventory = self.get_features(
            molecular_system,
            selection=selection,
            structure_index=structure_index,
            chemical_state=chemical_state,
            features=["hb donor", "aromatic ring"],
        )
        return modeler.from_receptor_features(
            inventory,
            receptor_profile="donor_aromatic_faces",
            donor_distances=donor_distances,
            aromatic_distances=aromatic_distances,
            radius=radius,
            max_hypotheses=max_hypotheses,
            name=name,
        )

    @arg_digest(config=_CONFIG)
    def from_complex(
        self,
        interaction_names,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        radius="0.15 nm",
        name=None,
        skip_digestion=False,
    ):
        """Build a query from named MolSysMT analyses stored on the source."""
        names = (
            [interaction_names]
            if isinstance(interaction_names, str)
            else list(interaction_names)
        )
        if not names or len(set(names)) != len(names):
            raise ValueError("Choose distinct stored interaction analyses.")
        if molecular_system is not None and selection is None:
            raise ValueError("Specify the ligand selection for an independent complex.")

        def build(source, atoms, frame, state):
            try:
                observations = {label: source.interactions[label] for label in names}
            except KeyError as error:
                raise ValueError(
                    f"No stored interaction analysis named {error.args[0]!r}."
                ) from error
            ligand = msm.select(
                source, selection=atoms, structure_indices=[frame], chemical_state=state
            )
            return modeler.from_interaction_collection(
                source,
                observations,
                ligand,
                structure_index=frame,
                radius=radius,
                name=name,
            )

        return self._workspace._read(
            build, molecular_system, selection, structure_index, chemical_state
        )

    def _run(self, method: Callable, source, selection, frame, state, options):
        if source is not None and selection is None:
            selection = "all"
        return self._workspace._read(
            lambda system, atoms, index, state: method(
                system,
                selection=atoms,
                structure_index=index,
                chemical_state=state,
                **options,
            ),
            source,
            selection,
            frame,
            state,
        )

    @arg_digest(config=_CONFIG)
    def build(self, molecular_system, *, method, skip_digestion=False, **options):
        """Run another native modeling route with explicitly prepared inputs."""
        from pharmacophoremt import model

        return model(molecular_system, method=method, **options)


class Validation:
    """Use prepared ligands and native validation from a view-scoped workspace."""

    def __init__(self, workspace):
        self._workspace = workspace
        self._validation_plot_id = None

    @arg_digest(config=_CONFIG)
    def capture_ligands(
        self, selections, *, structure_index=None, skip_digestion=False
    ):
        """Extract ordered, distinct prepared ligands from one displayed structure.

        Select complete ligands under the reference chemical state. Each copy
        has one local frame, at index zero. MolSysMT owns extraction and retains
        the source chemical-state records. Coordinates keep their input frame.
        """

        def capture(source, groups, frame, state):
            return [
                msm.extract(
                    source,
                    selection=atoms,
                    structure_indices=[frame],
                    to_form="molsysmt.MolSys",
                )
                for atoms in _ligand_selections(source, groups, frame, state)
            ]

        return self._workspace._read(
            capture, None, selections, structure_index, "reference"
        )

    @arg_digest(config=_CONFIG)
    def retrospective(
        self,
        pharmacophore,
        actives,
        decoys,
        *,
        evaluator_factory,
        score_method=None,
        ef_fractions=(0.01, 0.05, 0.1),
        bedroc_alpha=20.0,
        on_error="raise",
        skip_digestion=False,
        **evaluation_options,
    ):
        """Run native retrospective validation for a model or selected revision.

        ``evaluator_factory`` receives that query. Native scoring and cohort
        arguments retain their ordinary validation. Returns the full native report.
        """
        work = self._workspace
        work._view()
        query = work._model(pharmacophore)
        tool = validation.RetrospectiveValidator(
            query,
            evaluator=evaluator_factory(query),
            score_method=score_method,
        )
        return tool.run(
            actives,
            decoys,
            ef_fractions=ef_fractions,
            bedroc_alpha=bedroc_alpha,
            on_error=on_error,
            **evaluation_options,
        )

    @arg_digest(config=_CONFIG)
    def leave_one_out(
        self,
        molecules,
        *,
        modeler_class,
        evaluator_factory,
        modeler_kwargs=None,
        skip_digestion=False,
        **evaluation_options,
    ):
        """Delegate model construction and held-out evaluation to native LOO."""
        self._workspace._view()
        tool = validation.LeaveOneOutValidator(
            modeler_class,
            modeler_kwargs,
            evaluator_factory=evaluator_factory,
        )
        return tool.run(molecules, **evaluation_options)

    @arg_digest(config=_CONFIG)
    def last_panel_report(self, *, skip_digestion=False):
        """Return the latest successful panel recipe and detached native report."""
        work = self._workspace
        work._view()
        return deepcopy(work._last_panel_validation)

    @arg_digest(config=_CONFIG)
    def export_panel_evidence(self, *, skip_digestion=False):
        """Return the latest validation and its prepared inputs as portable JSON."""
        work = self._workspace
        work._view()
        snapshot, scope = work._last_panel_validation, work._last_panel_validation_scope
        if snapshot is None:
            raise ValueError("Run or open validation evidence in the panel first.")
        if scope["document"] is None:
            record = {
                key: value
                for key, value in snapshot.items()
                if key not in ("model_id", "presentation")
            }
            scope["document"] = validation.as_evidence_json(
                {**record, "prepared": scope["prepared"], "query": scope["query"]}
            )
        return scope["document"]

    @arg_digest(config=_CONFIG)
    def open_panel_evidence(self, text, *, skip_digestion=False):
        """Open detached validation JSON and return the latest panel report.

        The captured source indices remain local to the evidence. Leave-one-out
        poses are available through the retained prepared snapshots.
        """
        self._workspace._view()
        self._store_panel_validation(validation.from_evidence_json(text), document=text)
        self._workspace._notify()
        return self.last_panel_report()

    def _store_panel_validation(
        self, record, *, source_identity=None, model_id=None, document=None
    ):
        work = self._workspace
        presentation, evidence = self._validation_presentation(
            record["method"], record["structure_index"], record["report"]
        )
        if self._validation_plot_id is not None:
            _result_plot_service(work._view()).close(self._validation_plot_id)
            self._validation_plot_id = None
        work._last_panel_validation = {
            **{
                key: value
                for key, value in record.items()
                if key not in ("prepared", "query")
            },
            "model_id": model_id,
            "presentation": presentation,
        }
        work._last_panel_validation_scope = {
            "source_identity": source_identity,
            "evidence": {**evidence, "source_bound": source_identity is not None},
            "prepared": record["prepared"],
            "query": record["query"],
            "document": document,
        }

    @arg_digest(config=_CONFIG)
    def inspect_last_retrospective_ligand(self, input_index, *, skip_digestion=False):
        """Return the native evaluation of a zero-based active or decoy input.

        Includes the captured source structure and atom indices, recorded
        score and a detached inspection for ``scene.prepare_pose``. Failed
        evaluations retain their diagnostic and have no pose inspection.
        """
        snapshot, scope = self._panel_cohort("retrospective")
        index = self._panel_input_index(snapshot, input_index)
        return self._inspect_retrospective_ligand(snapshot, scope, index)

    @staticmethod
    def _inspect_retrospective_ligand(snapshot, scope, index):
        evaluation = deepcopy(snapshot["report"]["evaluations"][index])
        entry = scope["evidence"]["rows"][index]
        inspection = None
        if evaluation["status"] != "failed":
            inspection = _capture_poses(
                scope["prepared"][index],
                modeler.copy_pharmacophore(scope["query"]),
                evaluation,
            )
        return {
            "input_index": index,
            "label": entry["label"],
            "score": entry["score"],
            "evaluation": evaluation,
            "ligand_atom_indices": list(snapshot["ligand_atom_indices"][index]),
            "structure_index": snapshot["structure_index"],
            "inspection": inspection,
        }

    @arg_digest(config=_CONFIG)
    def plot_last_retrospective_scores(self, *, threshold=0.5, skip_digestion=False):
        """Show saved scores at or above a threshold in [0, 1].

        Each point opens the exact evaluated ligand and query. The card fixes
        the threshold at creation and includes observed zeros at threshold 0.
        Reopened validation evidence also supplies the geometry. Returns a
        Viewer card ID that is retired when a new validation report is stored.
        """
        if (
            isinstance(threshold, bool)
            or not isinstance(threshold, Real)
            or not 0 <= threshold <= 1
        ):
            raise ValueError("Enter a score threshold from 0 to 1.")
        threshold = float(threshold)
        snapshot, scope = self._panel_cohort("retrospective")
        plots = _result_plot_service(self._workspace._view())
        points = [
            {
                "key": str(row["input_index"]),
                "label": row["label"],
                "value": row["score"],
            }
            for row in scope["evidence"]["rows"]
            if row["score"] is not None and row["score"] >= threshold
        ]
        if not points:
            raise ValueError("No scored ligands meet the threshold.")

        def inspect(index):
            result = self._inspect_retrospective_ligand(snapshot, scope, index)
            label = f"{result['label']} · source structure {result['structure_index']}"
            return label, result["inspection"]

        return self._show_validation_poses(
            plots,
            scope,
            points,
            inspect,
            title=f"Retrospective scores ≥ {threshold}",
            y_label=snapshot["report"]["score_method"],
        )

    @arg_digest(config=_CONFIG)
    def select_last_retrospective_ligand(self, input_index, *, skip_digestion=False):
        """Select a ligand by its zero-based input index in the last panel retrospective.

        Indices follow the submitted active ligands and then the decoys. Returns
        the original atom indices and replaces the active selection in the view.
        Requires the same molecular system, revision and displayed structure.
        """
        snapshot, scope = self._panel_cohort("retrospective")
        index = self._panel_input_index(snapshot, input_index)
        return self._select_panel_ligand(snapshot, scope, index)

    @arg_digest(config=_CONFIG)
    def inspect_last_leave_one_out_round(self, input_index, *, skip_digestion=False):
        """Return the native round and retained pose for a zero-based held-out input.

        The detached result includes the training indices, original source
        atoms and structure, and a pose inspection suitable for ``scene.prepare_pose``.
        A round with no hypothesis retains its native outcome and has no pose inspection.
        """
        snapshot, scope = self._panel_cohort("loo")
        index = self._panel_input_index(snapshot, input_index)
        return self._inspect_leave_one_out_round(snapshot, scope, index)

    @staticmethod
    def _inspect_leave_one_out_round(snapshot, scope, index):
        native = next(
            row for row in snapshot["report"]["rounds"] if row["held_out_idx"] == index
        )
        result = deepcopy(native)
        evaluation = result.get("evaluation")
        return {
            "round": result,
            "training_indices": [
                candidate
                for candidate in range(snapshot["active_count"])
                if candidate != index
            ],
            "held_out_atom_indices": list(snapshot["ligand_atom_indices"][index]),
            "structure_index": snapshot["structure_index"],
            "inspection": None
            if evaluation is None
            else _capture_poses(
                scope["prepared"][index], result["pharmacophore"], evaluation
            ),
        }

    @arg_digest(config=_CONFIG)
    def select_last_leave_one_out_ligand(self, input_index, *, skip_digestion=False):
        """Select the original atoms of a zero-based held-out ligand in the evaluated view."""
        snapshot, scope = self._panel_cohort("loo")
        index = self._panel_input_index(snapshot, input_index)
        return self._select_panel_ligand(snapshot, scope, index)

    @arg_digest(config=_CONFIG)
    def plot_last_leave_one_out_rounds(self, *, skip_digestion=False):
        """Show a live score card for the latest panel or reopened LOO report.

        Each finite native fit is plotted by its original held-out input.
        Selecting a point displays the retained placement and hypothesis
        in an independent view. Rounds without a fit remain in the report.
        Returns a Viewer card ID. A new validation report retires the card.
        """
        snapshot, scope = self._panel_cohort("loo")
        plots = _result_plot_service(self._workspace._view())
        evidence = scope["evidence"]
        points = [
            {
                "key": row["id"],
                "label": f"Held-out ligand {int(row['id']) + 1}",
                "value": row["fit"],
            }
            for row in evidence["rounds"]
            if row["fit"] is not None
        ]
        if not points:
            raise ValueError("No leave-one-out round has a recorded fit.")

        def inspect(index):
            result = self._inspect_leave_one_out_round(snapshot, scope, index)
            return _loo_round_label(index, result["structure_index"]), result[
                "inspection"
            ]

        return self._show_validation_poses(
            plots,
            scope,
            points,
            inspect,
            title="Leave-one-out round fits",
            y_label="Fit",
        )

    def _show_validation_poses(self, plots, scope, points, inspect, *, title, y_label):
        work = self._workspace
        scores = {point["key"]: point["value"] for point in points}

        def select(event):
            if work._last_panel_validation_scope is not scope:
                return {"message": "Open a chart for the latest validation report."}
            key = event["key"]
            label, inspection = inspect(int(key))
            if inspection is None or inspection["original"] is None:
                errors = {} if inspection is None else inspection["pose_errors"]
                reason = errors.get(
                    "original", "The evaluation retained no original coordinates."
                )
                message = (
                    f"{label} · {y_label} {scores[key]:g} · "
                    f"Original pose unavailable · {reason}"
                )
                return {"message": message[:1000]}
            return {"presentation_id": work.scene.prepare_pose(inspection, title=label)}

        self._validation_plot_id = plots.show(
            "pharmacophoremt",
            points,
            select,
            tag="validation",
            title=title,
            y_label=y_label,
        )
        return self._validation_plot_id

    @staticmethod
    def _validation_presentation(kind, frame, report):
        def show(value):
            return (
                "Undefined" if value is None or not isfinite(value) else f"{value:.6g}"
            )

        if kind == "loo":
            summary = [
                f"Leave one out · structure {frame}",
                f"{report['n_retrieved']} of {report['n_molecules']} retrieved · recall {show(report['loo_recall'])}",
            ]
            rounds = []
            for row in report["rounds"]:
                outcome = row.get("evaluation")
                detail = "No hypothesis" if outcome is None else outcome["status"]
                fit = row["fit_value"]
                if fit is not None:
                    detail += f" · fit {show(fit)}"
                index = row["held_out_idx"]
                rounds.append(
                    {
                        "id": str(index),
                        "label": f"Held-out ligand {index + 1} · {detail}",
                        "fit": float(fit)
                        if fit is not None and isfinite(fit)
                        else None,
                    }
                )
            presentation = "\n".join(summary + [row["label"] for row in rounds])
            return presentation, {
                "token": uuid4().hex,
                "summary": "\n".join(summary),
                "rounds": rounds,
            }

        active_count, decoy_count = report["n_actives"], report["n_decoys"]
        summary = [
            f"Placed retrospective · structure {frame} · {report['score_method']}",
            f"{report['n_evaluated']} of {active_count + decoy_count} evaluated · {report['n_failed']} failed",
            f"Actives evaluated {report['n_actives_evaluated']} of {active_count} · decoys evaluated {report['n_decoys_evaluated']} of {decoy_count}",
            " · ".join(
                f"{key} {show(value)}"
                for key, value in report.items()
                if key in {"AUC", "BEDROC"} or key.startswith("EF@")
            ),
        ]
        scores = dict(zip(report["evaluated_indices"], report["scores"], strict=True))
        rows, details = [], []
        for outcome in report["evaluations"]:
            index = int(outcome["input_index"])
            active = index < active_count
            label = (
                f"Active {index + 1}" if active else f"Decoy {index - active_count + 1}"
            )
            score = scores.get(index)
            status = outcome["status"]
            diagnostic = None
            if score is not None:
                details.append(f"{label} · {status} · score {show(score)}")
            else:
                error = outcome["error"]
                message = error["message"][:200]
                stage = error.get("stage") or "evaluation"
                diagnostic = f"{status} · {stage} · {message}"
                details.append(f"{label} · {status} · {message}")
            rows.append(
                {
                    "input_index": index,
                    "label": label,
                    "active": active,
                    "score": None if score is None else float(score),
                    "status": status,
                    "diagnostic": diagnostic,
                }
            )
        return "\n".join(summary + details), {
            "token": uuid4().hex,
            "summary": "\n".join(summary),
            "rows": rows,
            "counts": {
                "active": report["n_actives_evaluated"],
                "decoy": report["n_decoys_evaluated"],
                "unscored": report["n_failed"],
            },
        }

    def _panel_cohort(self, kind):
        work = self._workspace
        work._view()
        snapshot = work._last_panel_validation
        if snapshot is None or snapshot["method"] != kind:
            label = "retrospective" if kind == "retrospective" else "leave-one-out"
            raise ValueError(f"Run {label} validation in the panel first.")
        return snapshot, work._last_panel_validation_scope

    @staticmethod
    def _panel_input_index(snapshot, input_index):
        if (
            isinstance(input_index, bool)
            or not isinstance(input_index, (int, np.integer))
            or not 0 <= int(input_index) < len(snapshot["ligand_atom_indices"])
        ):
            raise ValueError("Choose an input index from the latest validation cohort.")
        return int(input_index)

    def _select_panel_ligand(self, snapshot, scope, index):
        work = self._workspace
        view = work._view()
        identity = scope["source_identity"]
        if identity is None:
            raise ValueError(
                "Original atom selection requires the evaluated source view."
            )
        if (
            identity != work._frame_source_identity()
            or identity[2] != "synchronized"
            or snapshot["structure_index"] != view.current_structure_index
        ):
            raise ValueError("Return to the evaluated molecular system and structure.")
        atoms = list(snapshot["ligand_atom_indices"][index])
        view.active_selection.set(atoms)
        return atoms


class Screening:
    """Evaluate declared poses using the native scoring operations."""

    def __init__(self, workspace):
        self._workspace = workspace

    @contextmanager
    def _query_file(self, pharmacophore):
        work = self._workspace
        work._view()
        text = io.as_json(work._model(pharmacophore))
        with TemporaryDirectory(prefix="phmt-studio-query-") as directory:
            query = Path(directory) / "query.json"
            query.write_bytes(text.encode("utf-8"))
            yield query

    @arg_digest(config=_CONFIG)
    def plan_prepared(
        self,
        pharmacophore,
        *,
        compatibility,
        screening_method="placed",
        score_method=None,
        constructor_options=None,
        evaluation_options=None,
        on_error="record",
        skip_digestion=False,
    ):
        """Capture a model or revision as an exact native prepared-run plan."""
        with self._query_file(pharmacophore) as query:
            return screening.build_prepared_run_plan(
                query,
                screening_method=screening_method,
                score_method=score_method,
                compatibility=compatibility,
                constructor_options=constructor_options,
                evaluation_options=evaluation_options,
                on_error=on_error,
            )

    @arg_digest(config=_CONFIG)
    def attach_prepared(
        self,
        directory,
        *,
        plan=None,
        records=None,
        name=None,
        local_execution=False,
        skip_digestion=False,
    ):
        """Attach a local prepared run to the view and return its opaque ID.

        Supply a native plan and ordered records with path/work/source/occurrence
        keys to create a run directory and capture copies of the prepared H5MSM
        bytes. Include both ``sha256`` and ``bytes`` in a record to verify its
        expected file identity during capture. Supply the directory alone to
        reattach a saved request. Pass local_execution=True when the host permits
        the bounded direct worker.
        """
        self._workspace._view()
        job = screening.LocalPreparedScreeningRun(
            directory,
            plan=plan,
            records=records,
            name=name,
            local_execution=local_execution,
        )
        return self._attach(job)

    def _attach(self, job):
        work = self._workspace
        existing = work._prepared_runs.get(job.id)
        if existing is not None and (
            existing.directory != job.directory
            or existing.request_hash != job.request_hash
        ):
            raise ValueError(
                "This run is already attached with a different location or request."
            )
        work._prepared_runs[job.id] = job
        work._notify()
        return job.id

    @arg_digest(config=_CONFIG)
    def attach_pubchem3d_pilot(
        self,
        directory,
        snapshot_manifest,
        pharmacophore,
        *,
        max_trials=10_000,
        local_execution=False,
        skip_digestion=False,
    ):
        """Attach the three received PubChem3D conformers to a rigid seeded run.

        The manifest and its relative ``cid-*/prepared.h5msm`` files must be
        available locally. The chosen query must admit rigid seeded searching.
        Capture verifies prepared file hashes and retains the source SDF
        identities declared by the producer. Return the view-scoped run ID.
        """
        with self._query_file(pharmacophore) as query:
            job = screening.LocalPreparedScreeningRun.from_pubchem3d_pilot(
                directory,
                snapshot_manifest,
                query,
                max_trials=max_trials,
                local_execution=local_execution,
            )
        return self._attach(job)

    def _prepared(self, run_id):
        self._workspace._view()
        try:
            return self._workspace._prepared_runs[run_id]
        except KeyError as error:
            raise ValueError("Choose an attached prepared run.") from error

    @arg_digest(config=_CONFIG)
    def review_prepared(self, run_id, *, skip_digestion=False):
        """Return the captured native recipe and local worker bounds for review."""
        return self._prepared(run_id).review()

    @arg_digest(config=_CONFIG)
    def start_prepared(self, run_id, *, max_confirmations=None, skip_digestion=False):
        """Launch or resume one bounded worker and return without running science here."""
        return self._prepared(run_id).start(max_confirmations=max_confirmations)

    @arg_digest(config=_CONFIG)
    def stop_prepared(self, run_id, *, skip_digestion=False):
        """Request a stop at the next work confirmation boundary."""
        return self._prepared(run_id).stop()

    @arg_digest(config=_CONFIG)
    def prepared_progress(self, run_id, *, skip_digestion=False):
        """Read worker phase and confirmed counts without opening its database."""
        return self._prepared(run_id).progress()

    @arg_digest(config=_CONFIG)
    def inspect_prepared(self, run_id, *, skip_digestion=False):
        """Hand closed native evidence to the existing saved-run inspector."""
        job = self._prepared(run_id)
        with job.open_results() as reader:
            snapshot = self._saved_progress(reader)
            snapshot["first_outcomes"] = [
                {
                    "work_key": row["work_key"],
                    "source_key": row["source_key"],
                    "occurrence_key": row["occurrence_key"],
                    "status": row["native_result"]["status"],
                    "ranking_score": row["ranking_score"],
                    "score_method": row["score_method"],
                }
                for row in islice(reader.results(), 20)
            ]
            configuration = reader.configuration
        return self._remember_saved(
            job.result_path, job.name, snapshot, configuration, job=job
        )

    @arg_digest(config=_CONFIG)
    def export_prepared(
        self, run_id, path, *, file_format="jsonl", skip_digestion=False
    ):
        """Export confirmed prepared results with the native receipt after worker exit."""
        if file_format not in ("jsonl", "csv"):
            raise ValueError("Choose JSONL or CSV for the saved results.")
        with self._prepared(run_id).open_results() as reader:
            if file_format == "csv":
                return reader.to_csv(path)
            return reader.to_jsonl(path)

    @arg_digest(config=_CONFIG)
    def evaluate(
        self,
        pharmacophore,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        method="placed",
        evaluator_options=None,
        skip_digestion=False,
        **options,
    ):
        """Return a placed, rigid, or conformer result in its native representation."""
        return self._evaluate(
            pharmacophore,
            molecular_system,
            selection,
            structure_index,
            chemical_state,
            method,
            evaluator_options,
            options,
        )

    @arg_digest(config=_CONFIG)
    def evaluate_poses(
        self,
        pharmacophore,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        method="rigid",
        evaluator_options=None,
        evaluation_options=None,
        skip_digestion=False,
    ):
        """Capture the native report, query and independently owned pose systems.

        The fitted system is present only when the evaluator retained an
        alignment. The original system contains the selected atoms of the
        reported frame, once the result identifies that frame. An unresolved
        ensemble can return a report without either pose. Pose capture problems
        appear in `pose_errors` and leave the native report available. Use
        Scene.prepare_pose to visualize a captured system through the host.
        """
        if evaluation_options is not None and not isinstance(evaluation_options, dict):
            raise TypeError(
                "Evaluation options must be a dictionary for the selected method."
            )
        return self._evaluate(
            pharmacophore,
            molecular_system,
            selection,
            structure_index,
            chemical_state,
            method,
            evaluator_options,
            evaluation_options or {},
            capture=True,
        )

    @arg_digest(config=_CONFIG)
    def last_panel_evaluation(self, *, skip_digestion=False):
        """Return the latest placed evaluation and its exact panel query revision.

        The detached receipt includes the native report, query SHA-256, and
        the portable source recipe when the operation captured a snapshot.
        """
        self._workspace._view()
        return deepcopy(self._workspace._last_panel_evaluation)

    def _pose_evidence_view(self, report, identity):
        work = self._workspace
        view = work._view()
        structure_index = report["structure_index"]
        if (
            identity != work._frame_source_identity()
            or identity[2] != "synchronized"
            or structure_index != view.current_structure_index
        ):
            raise ValueError(
                "Return to the evaluated molecular system and structure, or evaluate the current pose."
            )
        policy = report["chemical_state"]
        displayed = getattr(view, "chemical_state_index", None)
        if displayed is not None or policy not in (None, "reference"):

            def matches_view(source, _selection, index, policy):
                visual_state = (
                    _resolve_chemical_state(source, "reference", index)
                    if displayed is None
                    else displayed
                )
                return _resolve_chemical_state(source, policy, index) == visual_state

            if not work._read(matches_view, None, "all", structure_index, policy):
                raise ValueError(
                    "The evaluation used a different chemical state from the displayed state."
                )
        return view

    @staticmethod
    def _placed_row(report, group, evidence_index):
        if group not in _PLACED_EVIDENCE_FIELDS:
            raise ValueError("Choose an evidence group from the placed-pose report.")
        rows = report[_PLACED_EVIDENCE_FIELDS[group]]
        if type(evidence_index) is not int or not 0 <= evidence_index < len(rows):
            raise ValueError("Choose an evidence row from the placed-pose report.")
        return rows[evidence_index]

    def _select_pose_evidence_atoms(self, report, identity, group, evidence_index):
        view = self._pose_evidence_view(report, identity)
        if group not in ("assignments", "clashes"):
            raise ValueError("Choose an assignment or exclusion clash from the report.")
        row = self._placed_row(report, group, evidence_index)
        atoms = (
            list(row["atom_indices"]) if group == "assignments" else [row["atom_index"]]
        )
        view.active_selection.set(atoms)
        return atoms

    @arg_digest(config=_CONFIG)
    def select_last_panel_evaluation_atoms(
        self, group, evidence_index, *, skip_digestion=False
    ):
        """Select the original atoms of a retained placed-pose report row.

        Use `group="assignments"` or `group="clashes"` and the zero-based
        index in that native list. Returns the selected original atom indices.
        The current view must match the evaluated molecular system, structure and
        chemical state. Replaces the view's active selection.
        """
        work = self._workspace
        evaluation = work._last_panel_evaluation
        scope = work._last_panel_evaluation_scope
        if scope is None:
            raise ValueError("Evaluate a placed pose before inspecting it in the view.")
        return self._select_pose_evidence_atoms(
            evaluation["report"], scope[1], group, evidence_index
        )

    @arg_digest(config=_CONFIG)
    def select_scored_structure_atoms(
        self, group, evidence_index, *, skip_digestion=False
    ):
        """Select original atoms from the retained report for the displayed structure.

        Use `group="assignments"` or `group="clashes"` and the zero-based
        index in that native list. Returns the original indices and replaces
        the view's active selection. Requires a current, scored structure
        evaluated in the displayed chemical state.
        """
        scores, row = self._scored_structure()
        return self._select_pose_evidence_atoms(
            row["report"], scores.source_identity, group, evidence_index
        )

    def _scored_structure(self):
        work = self._workspace
        scores = work._frame_scores
        index = work._view().current_structure_index
        if scores is None or scores.source_identity != work._frame_source_identity():
            raise ValueError(
                "Calculate structure scores for the current molecular system."
            )
        if not 0 <= index < len(scores.report["frames"]):
            raise ValueError("This structure has no retained evidence.")
        row = scores.report["frames"][index]
        if row["score"] is None:
            raise ValueError("This structure has no scored pose evidence.")
        return scores, row

    @arg_digest(config=_CONFIG)
    def last_studio_fit(self, *, skip_digestion=False):
        """Return an independent copy of the latest rigid result from Studio."""
        work = self._workspace
        work._view()
        inspection = work._last_studio_fit
        if inspection is None:
            return None
        return {
            "report": deepcopy(inspection["report"]),
            "query": modeler.copy_pharmacophore(inspection["query"]),
            "original": None
            if inspection["original"] is None
            else msm.copy(inspection["original"]),
            "fitted": None
            if inspection["fitted"] is None
            else msm.copy(inspection["fitted"]),
            "pose_errors": dict(inspection["pose_errors"]),
        }

    def _frame_scope(self, pharmacophore, source, selection, frame, state):
        query = self._workspace._model(pharmacophore)
        count, n_structures = msm.get(source, n_atoms=True, n_structures=True)
        if not 2 <= n_structures <= 32 or count > 256:
            raise ValueError(
                "Use a prepared view with 2–32 structures and at most 256 atoms."
            )
        atoms = msm.select(
            source, selection=selection, structure_indices=[frame], chemical_state=state
        )
        if not 1 <= len(atoms) <= 64 or query.n_interaction_sites > 64:
            raise ValueError(
                "Choose 1–64 candidate atoms and a query of up to 64 sites."
            )
        return query, [int(atom) for atom in atoms], n_structures

    @arg_digest(config=_CONFIG)
    def score_frames(
        self,
        pharmacophore,
        molecular_system=None,
        *,
        selection=None,
        structure_index=None,
        chemical_state="reference",
        evaluator_options=None,
        skip_digestion=False,
    ):
        """Read native checked pose coverage for each structure of a prepared source.

        Resolve the atom selection once in ``structure_index``. When omitted,
        use the displayed structure or structure zero of an explicit molecular
        system. Each structure retains its native evaluation and any failure.
        """
        if molecular_system is not None and selection is None:
            selection = "all"
        return self._workspace._read(
            lambda source, selected, frame, state: self._score_frames(
                pharmacophore, source, selected, frame, state, evaluator_options
            ),
            molecular_system,
            selection,
            structure_index,
            chemical_state,
        )

    def _score_frames(
        self, pharmacophore, source, selected, frame, state, evaluator_options
    ):
        query, atoms, count = self._frame_scope(
            pharmacophore, source, selected, frame, state
        )
        criterion = "checked_pose_coverage"
        evaluator = screening.PoseEvaluator(query, **(evaluator_options or {}))
        frames = []
        for index in range(count):
            (native,) = evaluator.run(
                [source],
                selection=atoms,
                structure_index=index,
                chemical_state=state,
                on_error="record",
            )
            frames.append(
                {
                    "structure_index": index,
                    "score": screening.get_screening_score(
                        native, score_method=criterion
                    ),
                    "report": native,
                }
            )
        return {
            "model_id": pharmacophore if isinstance(pharmacophore, str) else None,
            "model_name": query.name or "Selected model",
            "query_sha256": sha256(io.as_json(query).encode("utf-8")).hexdigest(),
            "selected_atom_indices": atoms,
            "selection_frame": frame,
            "chemical_state": state,
            "score_method": criterion + "@1",
            "frames": frames,
        }

    @arg_digest(config=_CONFIG)
    def plot_frame_scores(
        self,
        pharmacophore,
        *,
        selection=None,
        chemical_state="reference",
        evaluator_options=None,
        skip_digestion=False,
    ):
        """Evaluate the loaded prepared structures and open the owning Viewer card.

        The selection resolves once in the displayed structure. Each pose keeps
        its native report and score. Unscored structures keep their diagnostics.
        A complete scored series opens the floating plot.
        """
        work = self._workspace
        if not callable(getattr(work._view(), "on_frame_change", None)):
            raise RuntimeError(
                "Structure score plots require MolSysViewer's public on_frame_change callback."
            )

        model_id = pharmacophore if isinstance(pharmacophore, str) else None
        query = work._model(pharmacophore)
        if model_id is None:
            query = modeler.copy_pharmacophore(query)

        def evaluate(source, selected, index, state):
            return work._frame_source_identity(), self._score_frames(
                model_id if model_id is not None else query,
                source,
                selected,
                index,
                state,
                evaluator_options,
            )

        identity, report = work._read(evaluate, None, selection, None, chemical_state)
        self._present_frame_scores(report, identity, query, model_id)
        return self.frame_score_report()

    def _present_frame_scores(self, report, identity, query, model_id):
        work = self._workspace
        view = work._view()
        if identity != work._frame_source_identity():
            raise RuntimeError(
                "The displayed molecular source changed during the evaluation."
            )
        if not callable(getattr(view, "on_frame_change", None)):
            raise RuntimeError(
                "Structure score plots require MolSysViewer's public on_frame_change callback."
            )
        if [row["structure_index"] for row in report["frames"]] != list(
            range(msm.get(view.molsys, n_structures=True))
        ):
            raise ValueError(
                "The score report does not cover the loaded structures in their original order."
            )
        scores = [row["score"] for row in report["frames"]]
        report["plotted"] = all(score is not None for score in scores)
        if report["plotted"]:
            context = {}
            if "observations" in signature(view.trajectory_plot.show).parameters:
                context["observations"] = [
                    {
                        "schema": "pharmacophoremt.viewer-frame-scores@1",
                        "query_sha256": report["query_sha256"],
                        "score_method": report["score_method"],
                        "selected_atom_indices": report["selected_atom_indices"],
                        "chemical_state": report["chemical_state"],
                        **(
                            {"source_sha256": report["source_sha256"]}
                            if "source_sha256" in report
                            else {}
                        ),
                    }
                ]
            view.trajectory_plot.show(
                {"Checked pose coverage": scores},
                x_label="Loaded structure index",
                y_label="Coverage",
                title=f"Pharmacophore scores · {report['model_name']}",
                tag=work._frame_score_tag,
                **context,
            )
        elif work._frame_scores is not None and work._frame_scores.report["plotted"]:
            view.trajectory_plot.clear(tag=work._frame_score_tag)
        work._frame_scores = _StructureScores(
            identity, report, query, model_id, uuid4().hex
        )
        work._notify()

    @arg_digest(config=_CONFIG)
    def frame_score_report(self, *, skip_digestion=False):
        """Return detached structure scores and whether they match the loaded source."""
        work = self._workspace
        work._view()
        scores = work._frame_scores
        if scores is None:
            return None
        return {
            **deepcopy(scores.report),
            "source_current": scores.source_identity == work._frame_source_identity(),
        }

    @arg_digest(config=_CONFIG)
    def clear_frame_scores(self, *, skip_digestion=False):
        """Remove this view's owned score card and its associated report."""
        work = self._workspace
        view = work._view()
        if work._frame_scores is not None:
            if work._frame_scores.report["plotted"]:
                view.trajectory_plot.clear(tag=work._frame_score_tag)
            work._frame_scores = None
            work._notify()

    def _evaluate(
        self,
        pharmacophore,
        molecular_system,
        selection,
        structure_index,
        chemical_state,
        method,
        evaluator_options,
        options,
        *,
        capture=False,
    ):
        work = self._workspace
        if method not in _EVALUATORS:
            raise ValueError(f"Unknown evaluation method {method!r}.")
        query = work._model(pharmacophore)
        if capture:
            query = modeler.copy_pharmacophore(query)
            query.molecular_system = None
        evaluator = _EVALUATORS[method](query, **(evaluator_options or {}))
        if molecular_system is not None and selection is None:
            selection = "all"

        def evaluate(source, atoms, frame, state):
            frame_options = {"structure_index": frame}
            settings = options.copy()
            if method == "conformers":
                frame_options = {
                    "structure_indices": settings.pop("structure_indices", [frame])
                }
            report = evaluator.evaluate(
                source,
                selection=atoms,
                chemical_state=state,
                **frame_options,
                **settings,
            )
            return _capture_poses(source, query, report) if capture else report

        return work._read(
            evaluate, molecular_system, selection, structure_index, chemical_state
        )

    @arg_digest(config=_CONFIG)
    def inspect_saved(
        self, path, *, name=None, allow_legacy=False, skip_digestion=False
    ):
        """Attach a closed run and return its attachment ID and progress snapshot.

        This can verify a large file. Call from Python after the writer closes.
        The native reader closes before the addon panel receives the snapshot.
        """
        self._workspace._view()
        with ScreeningRunView.open(path, allow_legacy=allow_legacy) as reader:
            snapshot = self._saved_progress(reader)
            configuration = reader.configuration
        return self._remember_saved(path, name, snapshot, configuration)

    @arg_digest(config=_CONFIG)
    def page_saved_work(
        self,
        attachment_id,
        *,
        offset=0,
        limit=20,
        status=None,
        source_key=None,
        skip_digestion=False,
    ):
        """Read a bounded manifest-order page of exact saved work identities."""
        with self._open_saved(attachment_id) as reader:
            return self._page_work(
                reader, offset=offset, limit=limit, status=status, source_key=source_key
            )

    @staticmethod
    def _page_work(reader, *, offset=0, limit=20, status=None, source_key=None):
        if type(offset) is not int or offset < 0:
            raise ValueError("The work page offset must be a nonnegative integer.")
        if type(limit) is not int or limit <= 0:
            raise ValueError("The work page limit must be a positive integer.")
        configuration = reader.configuration
        with closing(reader.work_items(status=status, source_key=source_key)) as rows:
            records = list(islice(rows, offset, offset + limit + 1))
        return {
            "run_id": configuration["run_id"],
            "work_sha256": configuration["work_sha256"],
            "offset": offset,
            "limit": limit,
            "next_offset": offset + limit if len(records) > limit else None,
            "records": records[:limit],
        }

    @arg_digest(config=_CONFIG)
    def inspect_saved_work(self, attachment_id, work_key, *, skip_digestion=False):
        """Return the original native work item, outcome and attempt counts."""
        with self._open_saved(attachment_id) as reader:
            return reader.work_item(work_key)

    @arg_digest(config=_CONFIG)
    def rank_saved_work(
        self, attachment_id, *, score_method, limit=20, skip_digestion=False
    ):
        """Return the native top scored work under one explicit versioned criterion."""
        with self._open_saved(attachment_id) as reader:
            return reader.top_results(score_method=score_method, limit=limit)

    @arg_digest(config=_CONFIG)
    def plot_saved_work(
        self,
        attachment_id,
        *,
        score_method,
        pose="original",
        limit=20,
        max_run_bytes=None,
        skip_digestion=False,
    ):
        """Show a live Viewer card for the top scored work in a saved run.

        Selection verifies the original result file before preparing the
        requested original or fitted pose. Unavailable poses retain their
        score and diagnostic. The returned card ID belongs to the Viewer
        result-plot service. A new saved-work card replaces the previous one
        on this view. Displayed poses have their own lifetime.
        """
        work = self._workspace
        _check_rank_plot_limit(limit)
        plots = self._result_plot_service(pose)
        recipe, ranking = work.recipes.capture_saved(
            attachment_id,
            "rank",
            options={"score_method": score_method, "limit": limit},
            max_run_bytes=max_run_bytes,
        )
        expected_run = recipe["runs"]["run"]

        def inspect(work_key):
            return work.recipes._capture_saved(
                attachment_id,
                "poses",
                {"work_key": work_key},
                max_run_bytes,
                scalar_fallback=True,
                expected_run=expected_run,
            )[1]

        return self._plot_saved_ranking(
            plots,
            _ranking_presentation(ranking),
            inspect,
            pose=pose,
            title="Saved result scores",
        )

    def _result_plot_service(self, pose):
        if not isinstance(pose, str) or pose not in ("original", "fitted"):
            raise ValueError("Choose the original or fitted pose.")
        return _result_plot_service(self._workspace._view())

    def _plot_saved_ranking(self, plots, ranking, inspect, *, pose, title):
        points, keys = [], {}
        for row in ranking["records"]:
            work_key = row["work_key"]
            key = sha256(work_key.encode("utf-8")).hexdigest()
            keys[key] = work_key
            points.append(
                {
                    "key": key,
                    "value": row["ranking_score"],
                    "label": f"{work_key} · {row['occurrence_key']}"[:200],
                }
            )
        if not points:
            raise ValueError(
                "This saved run has no observed scores for the chosen criterion."
            )

        def select(event):
            work_key = keys[event["key"]]
            try:
                inspection = inspect(work_key)
                if inspection[pose] is None:
                    saved = inspection["work"]
                    outcome = saved["outcome"]
                    errors = inspection["pose_errors"]
                    reason = (
                        errors.get(pose)
                        or errors.get("original")
                        or "The evaluation retained no fitted coordinates."
                    )
                    message = (
                        f"{work_key} · {saved['status']} · "
                        f"Score {outcome['ranking_score']:g} · {outcome['score_method']} · "
                        f"{pose.capitalize()} pose unavailable · {reason}"
                    )
                    return {"message": message[:1000]}
                pose_title = f"{_saved_pose_label(inspection)} · {pose}"
                return {
                    "presentation_id": self._workspace.scene.prepare_pose(
                        inspection, pose=pose, title=pose_title
                    )
                }
            except (OSError, ValueError) as error:
                return {"message": str(error)[:1000]}

        return plots.show(
            "pharmacophoremt",
            points,
            select,
            tag="saved-work",
            title=title,
            y_label=ranking["summary"]["score_method"],
        )

    @arg_digest(config=_CONFIG)
    def inspect_saved_poses(self, attachment_id, work_key, *, skip_digestion=False):
        """Read saved evidence and available poses from a result-bound local input.

        Geometry is detached from the exact prepared snapshot and saved query.
        The native work item is returned even when a pose cannot be recovered.
        This operation never reruns matching, alignment or feature recognition.
        """
        with self._open_saved(attachment_id) as reader:
            return self._inspect_poses(
                reader, self._saved_run(attachment_id)["job"], work_key
            )

    @staticmethod
    def _inspect_poses(reader, job, work_key, *, unavailable_prepared=None):
        work = reader.work_item(work_key)
        outcome = work["outcome"]
        report = None if outcome is None else outcome["native_result"]
        result = {
            "work": work,
            "snapshot": None,
            "report": report,
            "query": None,
            "original": None,
            "fitted": None,
            "pose_errors": {},
        }
        if work["status"] in {"pending", "failed"}:
            reason = "This work item has no confirmed pose evaluation."
        elif report.get("structure_index") is None or not report.get(
            "selected_atom_indices"
        ):
            reason = "This evaluation does not identify one source structure and atom selection."
        elif job is None:
            reason = unavailable_prepared or (
                "No result-bound prepared snapshots are attached for this run."
            )
        elif job.plan.context["execution"]["screening_method"] not in {
            "placed",
            "rigid",
        }:
            reason = "This saved method does not have a supported single-pose receipt."
        else:
            try:
                source = job.read_pose_input(work_key)
                if (
                    source["run_id"] != work["run_id"]
                    or source["work_item"] != work["work_item"]
                ):
                    raise ValueError(
                        "Prepared input and outcome refer to different work items."
                    )
                query = io.from_json(reader.query_bytes.decode("utf-8"))
                poses = _capture_poses(source["molecular_system"], query, report)
            except (OSError, ValueError) as error:
                reason = str(error)
            else:
                return {**result, **poses, "snapshot": source["snapshot"]}
        result["pose_errors"]["original"] = reason
        return result

    @arg_digest(config=_CONFIG)
    def compare_saved(
        self,
        cohort,
        baseline,
        comparison,
        *,
        ef_fractions=(0.01, 0.05, 0.1),
        bedroc_alpha=20.0,
        skip_digestion=False,
    ):
        """Compare the current saved evidence for two distinct attachments.

        Each arm uses the native comparison descriptor with an ``attachment_id``
        from ``inspect_saved`` or ``inspect_prepared`` in place of ``run_view``.
        The shared cohort, complete work mappings, score criterion and optional
        causes/metadata are interpreted by the native comparison. Returns its
        complete detached report, including both arms and the paired subset.
        """
        self._workspace._view()
        if not all(
            isinstance(arm, dict) and "attachment_id" in arm
            for arm in (baseline, comparison)
        ):
            raise ValueError("Each arm requires an attached saved run.")
        if baseline["attachment_id"] == comparison["attachment_id"]:
            raise ValueError("Choose two distinct saved runs.")
        with ExitStack() as readers:
            arms = []
            for arm in (baseline, comparison):
                fields = dict(arm)
                if "run_view" in fields:
                    raise ValueError("Use an attachment ID to select each saved run.")
                view = readers.enter_context(
                    self._open_saved(fields.pop("attachment_id"))
                )
                arms.append(dict(fields, run_view=view))
            return validation.compare_screening_runs(
                cohort, *arms, ef_fractions=ef_fractions, bedroc_alpha=bedroc_alpha
            )

    @contextmanager
    def _open_saved(self, attachment_id):
        self._workspace._view()
        saved = self._saved_run(attachment_id)
        with ExitStack() as readers:
            if saved["exact_run"] is not None:
                reader, _ = readers.enter_context(
                    _exact_run(Path(saved["path"]), saved["exact_run"])
                )
            else:
                job = saved["job"]
                reader = readers.enter_context(
                    job.open_results()
                    if job is not None
                    else ScreeningRunView.open(
                        saved["path"],
                        allow_legacy=saved["configuration"]["format"]
                        == "pharmacophoremt.reference-ledger@1",
                    )
                )
            if reader.configuration != saved["configuration"]:
                raise ValueError(
                    "A saved run's identity changed. Attach it again from Python."
                )
            yield reader

    def _saved_run(self, attachment_id):
        if (
            not isinstance(attachment_id, str)
            or attachment_id not in self._workspace._saved_runs
        ):
            raise ValueError("Choose a saved run attached to this view.")
        return self._workspace._saved_runs[attachment_id]

    @staticmethod
    def _saved_progress(reader):
        return {
            "progress": reader.progress(),
            "first_items": list(islice(reader.work_items(), 20)),
        }

    def _remember_saved(
        self, path, name, snapshot, configuration, *, job=None, exact_run=None
    ):
        work = self._workspace
        key = str(Path(path).resolve())
        previous = next(
            (
                run_id
                for run_id, record in work._saved_runs.items()
                if record["path"] == key and record["exact_run"] == exact_run
            ),
            None,
        )
        run_id = previous or uuid4().hex
        work._saved_runs[run_id] = {
            "path": key,
            "label": name or Path(path).name,
            "configuration": configuration,
            "job": job,
            "exact_run": exact_run,
            **snapshot,
        }
        work._notify()
        return {**deepcopy(snapshot), "attachment_id": run_id}
