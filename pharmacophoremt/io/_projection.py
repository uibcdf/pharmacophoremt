"""Shared private admission and diagnostics behind public field projections."""

from math import isfinite
from pathlib import Path
from stat import S_IMODE
from tempfile import NamedTemporaryFile

from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt._private.arg_digestion.argument._contracts import (
    digest_center,
    digest_direction,
    digest_essential,
    digest_features,
    digest_radius,
    digest_weight,
)
from pharmacophoremt._private.smonitor.emitter import warn
from pharmacophoremt._private.smonitor.exceptions import (
    ArgumentError,
    ProjectionLossError,
)
from pharmacophoremt._private.smonitor.warnings import ProjectionLossWarning


def _options(return_report, on_loss):
    if type(return_report) is not bool:
        raise ArgumentError(argument="return_report", reason="expected a boolean")
    if not isinstance(on_loss, str) or on_loss not in {"warn", "raise", "ignore"}:
        raise ArgumentError(argument="on_loss", reason="choose warn, raise or ignore")


def _loss_policy(report, on_loss):
    fields = report["losses"]
    if not fields:
        return
    if on_loss == "raise":
        raise ProjectionLossError(operation=report["direction"], fields=list(fields))
    if on_loss == "warn":
        warn(ProjectionLossWarning(operation=report["direction"], fields=list(fields)))


def _sphere_export(model, operation, types, directed_types, on_loss):
    from pharmacophoremt.pharmacophore import Pharmacophore

    if not isinstance(model, Pharmacophore):
        raise ArgumentError(argument="pharmacophore", reason="expected a Pharmacophore")
    report = {"direction": operation, "losses": [], "loss_details": {}}
    rows = []
    unsupported = False
    for index, site in enumerate(model.interaction_sites):
        feature, *alternatives = digest_features(site.features)
        type_name = types.get(feature)
        directed = site.shape_name == "sphere and vector"
        losses = {}
        if alternatives:
            losses["features"] = "only the first feature can be represented"
        if not digest_essential(site.essential):
            losses["essential"] = "the imported site is essential"
        if digest_weight(site.weight) != 1:
            losses["weight"] = "the imported site has weight one"
        if type_name is None:
            losses["features"] = f"no representation for {feature!r}"
        if site.shape_name not in {"sphere", "sphere and vector"} or (
            directed and type_name not in directed_types
        ):
            losses["shape"] = (
                f"no representation for {site.shape_name!r} with {feature!r}"
            )
        for field, detail in losses.items():
            key = f"interaction_sites[{index}].{field}"
            report["losses"].append(key)
            report["loss_details"][key] = detail
        if type_name is None or "shape" in losses:
            unsupported = True
            continue
        center = tuple(
            float(x)
            for x in puw.get_value(digest_center(site.center), to_unit="angstroms")
        )
        radius = float(puw.get_value(digest_radius(site.radius), to_unit="angstroms"))
        if radius <= 0 or not all(isfinite(x) for x in (*center, radius)):
            raise ArgumentError(
                argument=f"interaction_sites[{index}].shape",
                reason="geometry cannot be represented in angstroms",
            )
        direction = digest_direction(site.direction).tolist() if directed else None
        rows.append((type_name, center, radius, direction))
    _loss_policy(report, "raise" if unsupported else on_loss)
    return rows, report


def _write_export(path, contents):
    destination = Path(path).resolve()
    mode = S_IMODE(destination.stat().st_mode) if destination.exists() else None
    with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_bytes(contents)
        if mode is not None:
            temporary.chmod(mode)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
