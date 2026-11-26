"""Public result contracts; native evaluators retain their option domains."""

from argdigest import DigestConfig, FunctionContract

from pharmacophoremt import _argdigest

from .argument._contracts import digest_molecules, digest_skip_digestion

CONTRACTS = [
    FunctionContract(
        caller=f"pharmacophoremt.validation.saved_results.{name}", admits="signature"
    )
    for name in ("summarize_screening_results", "compare_screening_results")
] + [
    FunctionContract(
        caller="pharmacophoremt.validation.rigid_consensus.summarize_rigid_consensus",
        admits="signature",
    ),
    FunctionContract(
        caller="pharmacophoremt.validation.screening_runs.summarize_screening_run",
        admits="signature",
    ),
    FunctionContract(
        caller="pharmacophoremt.validation.screening_runs.compare_screening_runs",
        admits="signature",
    ),
    FunctionContract(
        caller="pharmacophoremt.validation.retrospective.__init__", admits="signature"
    ),
    FunctionContract(
        caller="pharmacophoremt.validation.loo.__init__", admits="signature"
    ),
    FunctionContract(
        caller="pharmacophoremt.validation.loo.run",
        admits="any",
        description="Forward options intact to the evaluator returned by the factory.",
    ),
]

CONFIG = DigestConfig(
    digestion_source=_argdigest.DIGESTION_SOURCE,
    digestion_style=_argdigest.DIGESTION_STYLE,
    standardizer=_argdigest.STANDARDIZER,
    strictness=_argdigest.STRICTNESS,
    skip_param=_argdigest.SKIP_PARAM,
    function_source=__name__,
    contract_owner="definition",
)

# Digest only the LOO run's input collection and the local boolean control.
# The constructor checks its own invariants and borrows the modeler's options.
# The factory may return an application subclass with its own run options.
ARGUMENT_DIGESTERS = {
    "molecules": digest_molecules,
    "skip_digestion": digest_skip_digestion,
}
LOO_CONFIG = DigestConfig(
    digestion_source=__name__,
    digestion_style="registry",
    strictness="ignore",
    function_source=__name__,
    contract_owner="definition",
)


CONTRACTS += [
    FunctionContract(
        caller=f"pharmacophoremt.validation.evidence.{name}", admits="signature"
    )
    for name in ("as_evidence_json", "from_evidence_json")
]

EVIDENCE_CONFIG = DigestConfig(
    argument_digestion=False,
    standardizer=None,
    function_source=__name__,
    contract_owner="definition",
)
