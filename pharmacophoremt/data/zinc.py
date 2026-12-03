import string
from os import fspath

from argdigest import arg_digest
from smonitor import signal

from pharmacophoremt._private.arg_digestion.zinc import CONFIG

# ZINC Tranche mapping definitions (Rescued from legacy)
MW_BINS = [200, 250, 300, 325, 350, 375, 400, 425, 450, 500, 550]
LOGP_BINS = [-1, 0, 1, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6]
ROW_NAMES = string.ascii_uppercase[:11]

PREDEFINED_SUBSETS = {
    "Drug-Like": [(-1, 5), (250, 500)],
    "Lead-Like": [(-1, 3.5), (300, 350)],
    "Fragments": [(-1, 3.5), (200, 250)],
    "Goldilocks": [(2, 3), (300, 350)],
}


class ZincDownloader:
    """Legacy ZINC entry point for an unavailable acquisition route."""

    @arg_digest(config=CONFIG)
    def __init__(self, download_path="./zinc_data", *, skip_digestion=False):
        """Remember a destination path without creating a directory."""
        fspath(download_path)
        self.download_path = download_path

    @signal(tags=["data", "zinc", "download"])
    @arg_digest(config=CONFIG)
    def download_subset(
        self,
        mw_range=(200, 500),
        logp_range=(-1, 5),
        file_format="smi",
        skip_digestion=False,
    ):
        """Raise `NotImplementedError` for the unavailable ZINC acquisition."""
        raise NotImplementedError(
            "ZINC acquisition is unavailable in PharmacophoreMT. "
            "Supply a prepared collection to the prepared screening API."
        )
