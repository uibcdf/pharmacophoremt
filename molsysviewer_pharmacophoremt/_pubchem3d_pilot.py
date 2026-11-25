"""Receive the fixed PubChem3D pilot's prepared artifacts for a Studio run."""

import json
from pathlib import Path

from ._prepared_run import _bytes, _declared_identity, _hash

_SCHEMA = "pharmacophoremt.pubchem3d-prepared-snapshots@1"
_PLAN_SHA256 = "c3d5cf966de3538c9cd9c2864b6ddba96e2c60d0fe2214c926794bab5054b9df"
_CONFORMERS = (
    (1983, "000007BF00000001"),
    (2244, "000008C400000001"),
    (2519, "000009D700000001"),
)


def _pilot_inputs(snapshot_manifest):
    manifest = Path(snapshot_manifest).resolve()
    raw = _bytes(manifest)
    saved = json.loads(raw)
    if (
        not isinstance(saved, dict)
        or saved.get("schema") != _SCHEMA
        or saved.get("plan_sha256") != _PLAN_SHA256
    ):
        raise ValueError(
            "Expected the prepared manifest for the fixed PubChem3D pilot."
        )
    rows = saved.get("records")
    if not isinstance(rows, list) or len(rows) != len(_CONFORMERS):
        raise ValueError("The PubChem3D pilot requires all three prepared conformers.")

    records = []
    provenance = []
    for ordinal, (row, (cid, conformer)) in enumerate(
        zip(rows, _CONFORMERS, strict=True)
    ):
        if (
            not isinstance(row, dict)
            or type(row.get("cid")) is not int
            or row["cid"] != cid
            or row.get("conformer_id") != conformer
        ):
            raise ValueError(
                "The PubChem3D pilot selection or conformer order changed."
            )
        source = row.get("source_sdf")
        if not isinstance(source, dict):
            raise ValueError(f"Missing source SDF identity for PubChem CID {cid}.")
        identity = _declared_identity(row)
        records.append(
            {
                "work_key": f"pubchem:{cid}:conformer:{conformer}:structure:0",
                "source_key": f"PubChemCID:{cid}",
                "occurrence_key": f"selected:{ordinal}",
                # The historic absolute paths remain in the receipt. The
                # producer's directory layout allows relocating the artifacts.
                "path": manifest.parent / f"cid-{cid}" / "prepared.h5msm",
                **identity,
            }
        )
        provenance.append(
            {
                "cid": cid,
                "conformer_id": conformer,
                "prepared_h5msm": identity,
                "source_sdf": _declared_identity(source),
            }
        )
    return records, {
        "prepared_snapshot": {
            "provider": "PubChem3D",
            "manifest_sha256": _hash(raw),
            "receiving_plan_sha256": _PLAN_SHA256,
            "records": provenance,
        },
        "preparation": "PubChem3D pilot native H5MSM readbacks from supplied conformers",
        "features": "classical_atomic_formal@1",
        "index": None,
        "grouping": "one-selected-conformer-per-received-CID@1",
        "numerical": {"backend_threads": 1},
    }
