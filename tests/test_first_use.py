import json
from pathlib import Path

import pytest

from pharmacophoremt import io
from pharmacophoremt.data.zinc import ZincDownloader


def test_bundled_demo_runs_native_query_round_trip(tmp_path):
    from pharmacophoremt import demo

    destination = tmp_path / "example-query.json"
    io.to_json(demo.pharmacophore, str(destination))
    query = io.load(str(destination))
    assert query.n_interaction_sites == 2
    assert [site.features for site in query.interaction_sites] == [
        ["hydrophobicity"],
        ["hb acceptor"],
    ]

    packaged_sample = Path(demo.pharmacophore_pharmer_file)
    assert packaged_sample.is_file()
    assert len(json.loads(packaged_sample.read_text())["points"]) == 19


@pytest.mark.parametrize("skip_digestion", [False, True])
def test_zinc_reports_unavailable_acquisition_without_creating_a_directory(
    tmp_path, capsys, skip_digestion
):
    destination = tmp_path / "zinc"
    downloader = ZincDownloader(destination)

    with pytest.raises(NotImplementedError, match="ZINC acquisition is unavailable"):
        downloader.download_subset(skip_digestion=skip_digestion)

    assert not destination.exists()
    assert capsys.readouterr().out == ""
