"""Signature contracts for the legacy ZINC acquisition entry points."""

from argdigest import DigestConfig, FunctionContract

CONTRACTS = [
    FunctionContract(
        caller=f"pharmacophoremt.data.zinc.ZincDownloader.{method}", admits="signature"
    )
    for method in ("__init__", "download_subset")
]

CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
