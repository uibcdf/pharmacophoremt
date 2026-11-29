"""Native I/O contracts with reader-owned options and scientific validation."""

from argdigest import DigestConfig, FunctionContract

from .argument._contracts import digest_skip_digestion

ARGUMENT_DIGESTERS = {"skip_digestion": digest_skip_digestion}

CONTRACTS = [
    FunctionContract(caller=f"pharmacophoremt.io.phmt.{name}", admits="signature")
    for name in ("as_json", "from_json", "load_json", "load_yaml", "to_json", "to_yaml")
]
CONTRACTS.append(
    FunctionContract(
        caller="pharmacophoremt.io.load",
        admits="any",
        description="The selected reader or molecular provider admits its own options.",
    )
)

# Python open owns path/descriptor admission; native codec bodies own validated
# model/schema/quantity reconstruction. Do not normalize opaque values here.
CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)

DISPATCH_CONFIG = DigestConfig(
    digestion_source=__name__,
    digestion_style="registry",
    standardizer=None,
    strictness="ignore",
    function_source=__name__,
    contract_owner="definition",
)
