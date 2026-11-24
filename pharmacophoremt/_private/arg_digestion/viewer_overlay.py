"""Closed admission for the cached MolSysViewer overlay call."""

from argdigest import DigestConfig, FunctionContract

from .argument._contracts import digest_skip_digestion
from .argument.view import digest_view


def _viewer_tag(value):
    """Forward the exact tag for the viewer to validate."""
    return value


ARGUMENT_DIGESTERS = {
    "view": digest_view,
    "tag": _viewer_tag,
    "skip_digestion": digest_skip_digestion,
}
CONTRACTS = [
    FunctionContract(
        caller="pharmacophoremt.pharmacophore.add_to_molsysviewer", admits="signature"
    )
]
CONFIG = DigestConfig(
    digestion_source=__name__,
    digestion_style="registry",
    strictness="error",
    function_source=__name__,
    contract_owner="definition",
)
