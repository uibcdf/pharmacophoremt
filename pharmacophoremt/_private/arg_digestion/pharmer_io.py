"""Definition-owned admission for the public foreign query projections."""

from argdigest import DigestConfig, FunctionContract

CONTRACTS = [
    FunctionContract(caller=f"pharmacophoremt.io.{name}", admits="signature")
    for name in (
        "pharmer.from_pharmer",
        "pharmer.to_pharmer",
        "ligandscout.to_ligandscout",
    )
]

CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
