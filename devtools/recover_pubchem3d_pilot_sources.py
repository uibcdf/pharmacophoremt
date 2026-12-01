"""Recover the three original PubChem3D SDFs from a new acquisition offline."""

import argparse
import gzip
import json
import re
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo

from phmt_test_support.pubchem3d_receiving_pilot import validate_acquisition

_EVIDENCE = Path(__file__).resolve().parents[1] / "devguide/evidence"
_PLAN = _EVIDENCE / "pubchem3d_pilot_plan_20261107.json"
_ARCHIVE = _EVIDENCE / "pubchem3d_pilot_20261107_public.json.gz"
_ARCHIVE_SHA256 = "73fc30fbbc8bd57b492860ea3785c1236d06c3b642e142ba7ecc50523e3e95bf"
_HEADER = re.compile(rb"(  -OEChem-)[0-9]{10}(3D\r?\n)")


def _restore_header(raw, request_time):
    lines = raw.splitlines(keepends=True)
    header = _HEADER.fullmatch(lines[1]) if len(lines) > 1 else None
    if header is None:
        raise ValueError("Expected a timestamped OEChem 3D header")
    timestamp = datetime.fromisoformat(request_time).astimezone(
        ZoneInfo("America/New_York")
    )
    return b"".join(
        [
            lines[0],
            header[1] + timestamp.strftime("%m%d%y%H%M").encode() + header[2],
            *lines[2:],
        ]
    )


def recover(acquisition, output):
    """Write a separate acquisition only when all historic byte identities verify."""
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    current = validate_acquisition(_PLAN, acquisition)
    archive = _ARCHIVE.read_bytes()
    if sha256(archive).hexdigest() != _ARCHIVE_SHA256:
        raise ValueError("Unexpected SHA-256 for the original source archive")
    history = json.loads(gzip.decompress(archive))["source_request_metadata"]
    if history["plan_sha256"] != current["plan_sha256"]:
        raise ValueError("The source archive must bind the same receiving plan")

    requests = {
        row["requested_url"].split("/")[-2]: row
        for row in history["requests"]
        if row["kind"] == "conformer_sdf"
    }
    payloads, records = {}, []
    for original, row in zip(history["records"], current["records"], strict=True):
        conformer = original["conformer_id"]
        if (row["cid"], row["conformer_id"]) != (original["cid"], conformer):
            raise ValueError(f"Unexpected received conformer for CID {row['cid']}")
        request = requests[conformer]
        received = row["sdf"]
        raw = Path(received["path"]).read_bytes()
        received_identity = {key: received[key] for key in ("bytes", "sha256")}
        actual = {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        if actual != received_identity:
            raise ValueError(f"Received source changed for CID {row['cid']}")
        candidate = _restore_header(raw, request["started_at_utc"])
        expected = {key: request["body"][key] for key in ("bytes", "sha256")}
        if {
            "bytes": len(candidate),
            "sha256": sha256(candidate).hexdigest(),
        } != expected:
            raise ValueError(f"Historical source recovery failed for CID {row['cid']}")

        name = f"{conformer}.sdf"
        payloads[name] = candidate
        records.append(
            {
                "cid": row["cid"],
                "conformer_id": conformer,
                "status": "received",
                "sdf": {"path": name, **expected},
                "live_sdf": received_identity,
                "archive_request_started_at_utc": request["started_at_utc"],
            }
        )

    receipt = {
        "schema": "pharmacophoremt.dev.pubchem3d_historical_source_recovery@1",
        "plan_sha256": current["plan_sha256"],
        "live_acquisition_sha256": current["acquisition_sha256"],
        "historical_archive_sha256": _ARCHIVE_SHA256,
        "method": "restore export timestamp in the OEChem header and verify the original SHA-256",
        "records": records,
    }
    with TemporaryDirectory(
        dir=output.parent, prefix=".pubchem3d-recovery-"
    ) as scratch:
        stage = Path(scratch) / "sources"
        stage.mkdir()
        for name, candidate in payloads.items():
            (stage / name).write_bytes(candidate)
        (stage / "acquisition.json").write_text(
            json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
        )
        stage.rename(output)
    return output / "acquisition.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "acquisition", type=Path, help="fresh verified acquisition manifest"
    )
    parser.add_argument(
        "output", type=Path, help="new directory for the recovered source files"
    )
    args = parser.parse_args()
    try:
        manifest = recover(args.acquisition, args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(manifest)


if __name__ == "__main__":
    main()
