"""Digest retrospective-owned inputs and preserve the evaluator's options."""

from argdigest import DigestConfig, FunctionContract

from .argument._contracts import (
    digest_actives,
    digest_bedroc_alpha,
    digest_decoys,
    digest_ef_fractions,
    digest_on_error,
    digest_skip_digestion,
)

ARGUMENT_DIGESTERS = {
    "actives": digest_actives,
    "decoys": digest_decoys,
    "ef_fractions": digest_ef_fractions,
    "bedroc_alpha": digest_bedroc_alpha,
    "skip_digestion": digest_skip_digestion,
    "on_error": digest_on_error,
}
CONTRACTS = [
    FunctionContract(
        caller="pharmacophoremt.validation.retrospective.run",
        admits="any",
        description="The evaluator selected at construction admits its own options.",
    )
]
CONFIG = DigestConfig(
    digestion_source=__name__,
    digestion_style="registry",
    standardizer=None,
    strictness="ignore",
    function_source=__name__,
    contract_owner="definition",
)
