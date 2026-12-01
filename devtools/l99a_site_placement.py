"""Receive a declared common site transformation for the L99A experiment."""

from hashlib import sha256

import molsysmt as msm
import numpy as np

from pharmacophoremt import pyunitwizard as puw

POSE_COORDINATE_PRECISION = 10


def pose_coordinate_digest(angstrom):
    """Hash ordered angstrom coordinates with the frozen preparation precision."""
    canonical = np.ascontiguousarray(
        np.round(angstrom, POSE_COORDINATE_PRECISION), dtype="<f8"
    )
    return sha256(canonical.tobytes()).hexdigest()


def place_site_relative(
    poses,
    *,
    rotation,
    translation,
    relative_landmarks,
    receptor_landmarks,
    tolerance_nm,
):
    """Verify ordered landmarks, then place the complete pose series independently."""
    rotation = np.asarray(rotation, dtype=float)
    displacement = np.asarray(puw.get_value(translation, to_unit="nm"), dtype=float)
    if rotation.shape != (3, 3) or not np.isfinite(rotation).all():
        raise ValueError("Expected one finite 3 × 3 rotation for the whole site")
    if displacement.shape != (3,) or not np.isfinite(displacement).all():
        raise ValueError("Expected one finite length vector for the whole site")
    if not np.isfinite(tolerance_nm) or tolerance_nm <= 0:
        raise ValueError("Landmark tolerance must be finite and positive")

    source = np.asarray(puw.get_value(relative_landmarks, to_unit="nm"), dtype=float)
    target = np.asarray(puw.get_value(receptor_landmarks, to_unit="nm"), dtype=float)
    if (
        source.ndim != 2
        or source.shape[1] != 3
        or len(source) < 3
        or source.shape != target.shape
        or not np.isfinite(source).all()
        or not np.isfinite(target).all()
        or np.linalg.matrix_rank(source - source[0], tol=tolerance_nm) < 2
        or np.linalg.matrix_rank(target - target[0], tol=tolerance_nm) < 2
    ):
        raise ValueError("Expected corresponding, noncollinear site landmarks")

    # MolSysMT validates proper rotations and owns the coordinate edits.
    restored = msm.structure.rotate(relative_landmarks, rotation=rotation)
    restored = msm.structure.translate(restored, translation=translation)
    errors = np.linalg.norm(puw.get_value(restored, to_unit="nm") - target, axis=1)
    max_error = float(errors.max())
    if max_error > tolerance_nm:
        raise ValueError(
            "Site transform does not recover the ordered receptor landmarks"
        )

    placed = msm.structure.rotate(poses, rotation=rotation)
    msm.structure.translate(placed, translation=translation, in_place=True)
    return placed, max_error
