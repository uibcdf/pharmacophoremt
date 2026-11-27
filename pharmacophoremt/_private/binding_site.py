"""Receive a saved BindingMT association through its historical replay API."""

from pathlib import Path
from tempfile import TemporaryDirectory

from depdigest import dep_digest


@dep_digest("bindingmt")
def _read_binding_site(site_json, hypothesis_json):
    from bindingmt import BindingSite

    if not hasattr(BindingSite, "load_pharmacophore"):
        raise RuntimeError(
            "Use a BindingMT version that can open saved pharmacophore associations."
        )

    limit = 2 * 1024**2
    texts = (site_json, hypothesis_json)
    if any(not isinstance(text, str) or len(text) > limit for text in texts):
        raise ValueError("Supply both JSON documents, each up to 2 MiB.")
    site_bytes, hypothesis_bytes = (text.encode("utf-8") for text in texts)
    if any(not 0 < len(data) <= limit for data in (site_bytes, hypothesis_bytes)):
        raise ValueError("Supply both JSON documents, each up to 2 MiB.")

    with TemporaryDirectory(prefix="phmt-binding-site-") as directory:
        site_file = Path(directory) / "site.json"
        hypothesis_file = Path(directory) / "hypothesis.json"
        site_file.write_bytes(site_bytes)
        hypothesis_file.write_bytes(hypothesis_bytes)
        site = BindingSite.read(site_file, experimental=True)
        model = site.load_pharmacophore(hypothesis_file)
    if model is None:
        raise ValueError("The BindingSite has no saved pharmacophore association.")
    return model, {
        "site": site.definition_ref,
        "association": site.pharmacophore_association,
        "current_assessment": "not_performed",
    }
