"""Run trusted checkout recipes in order and compare their saved text."""

import contextlib
import io
import json
from pathlib import Path

_BOOK = Path(__file__).resolve().parents[3] / "docs/content/cookbook"


def replay(filename):
    path = _BOOK / filename
    cells = json.loads(path.read_text())["cells"]
    scope = {}
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        assert cell["execution_count"] is not None
        assert not any(item["output_type"] == "error" for item in cell["outputs"])
        expected = "".join(
            "".join(item["text"])
            for item in cell["outputs"]
            if item.get("name") == "stdout"
        )
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            exec(
                compile("".join(cell["source"]), f"{path}:{cell['id']}", "exec"), scope
            )
        assert output.getvalue() == expected, cell["id"]
    return scope
