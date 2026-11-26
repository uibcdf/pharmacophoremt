"""Receive addon trajectory or validation evidence in live native Qt windows."""

import argparse
import json
from pathlib import Path
from time import monotonic, sleep
from unittest.mock import patch

import molsysmt as msm
import molsysviewer.standalone_qt as qt
import numpy as np
import psutil
from molsysviewer.standalone_qt import QtViewChannel
from PySide6.QtCore import QCoreApplication, QEvent, qVersion
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QFileDialog

from pharmacophoremt import pyunitwizard as puw


def probe(recipe, source, outputs, *, ownership_only=False, validation_evidence=False):
    system = None if validation_evidence else msm.h5msm.read(str(source))
    parent = psutil.Process()
    peak = 0
    with patch.object(
        qt, "_qt_shell_state_path", return_value=outputs / "shell-state.json"
    ):
        runtime = qt.create_standalone_qt0_window(
            system,
            title="PharmacophoreMT receiving",
            discover_addons=False,
            addon_modules=["molsysviewer_pharmacophoremt"],
            apply_project_config=False,
            width=1000,
            height=720,
        )
        app, window, web = runtime["app"], runtime["window"], runtime["webview"]
        view = web._molsysviewer_view
        host = view.addons.manager.presentations
        started = monotonic()
        deadline = started + (130 if validation_evidence else 105)
        stages = {}

        def mark(label):
            stages[label] = round(monotonic() - started, 3)
            print(f"{label} at {stages[label]:.3f} s", flush=True)

        def wait(condition, label):
            nonlocal peak
            while monotonic() < deadline:
                app.processEvents()
                rss = parent.memory_info().rss
                for process in parent.children(recursive=True):
                    try:
                        rss += process.memory_info().rss
                    except psutil.NoSuchProcess:
                        pass
                peak = max(peak, rss)
                memory = psutil.virtual_memory()
                if rss > 3 * 1024**3 or memory.available < 0.2 * memory.total:
                    raise RuntimeError(
                        "The Qt probe reached its shared workstation limit."
                    )
                if condition():
                    return
                sleep(0.025)
            raise RuntimeError(f"Timed out waiting for {label}.")

        def js(target, code):
            answer = []
            target.page().runJavaScript(code, answer.append)
            wait(lambda: bool(answer), "the WebEngine response")
            return answer[0]

        def selector(query):
            return f"document.querySelector({json.dumps(query)})"

        def rendered(target):
            bridge = target._molsysviewer_qt_bridge
            return bridge.ready and not bridge.queue and bridge.inflight is None

        def click(target, query):
            element = selector(query)
            assert js(
                target,
                f"(() => {{const e={element}; if(!e || e.disabled) return false; e.click(); return true;}})()",
            )

        def upload(query, text, filename):
            assert js(
                web,
                f"""(() => {{
                const input = {selector(query)};
                const transfer = new DataTransfer();
                transfer.items.add(new File([{json.dumps(text)}], {json.dumps(filename)}, {{type:'application/json'}}));
                input.files = transfer.files;
                input.dispatchEvent(new Event('change'));
                return true;
            }})()""",
            )

        def receive_validation():
            status = "#pharmt-validation-file-status"
            input_selector = "#pharmt-validation-file"
            click(web, f".pharmt-task:has({input_selector}) > summary")

            def open_evidence(path, expected):
                upload(input_selector, path.read_text(encoding="utf-8"), path.name)
                wait(
                    lambda: (
                        js(web, f"{selector(status)}?.textContent")
                        == "Opened detached validation evidence."
                        and expected
                        in js(
                            web, f"{selector('#pharmt-validation-report')}?.textContent"
                        )
                    ),
                    f"the detached {path.name} report",
                )

            open_evidence(recipe, "3 of 4 evaluated · 1 failed")
            assert js(
                web,
                "(() => {const e=document.querySelector('#pharmt-validation-threshold');"
                "e.value='0'; e.dispatchEvent(new Event('input')); return true;})()",
            )
            table = json.loads(
                js(
                    web,
                    "JSON.stringify([...document.querySelectorAll('#pharmt-threshold-table tbody tr')].map(row=>[...row.cells].map(cell=>cell.textContent)))",
                )
            )
            assert ["Decoy 1", "0", "At or above", "not matched"] in table
            assert any(row[0] == "Active 2" and row[2] == "Unscored" for row in table)
            mark("Retrospective evidence reopened")

            open_evidence(source, "3 of 3 retrieved · recall 1")
            assert js(
                web,
                "(() => {const e=document.querySelector('#pharmt-loo-round');"
                "e.value='1'; e.dispatchEvent(new Event('change')); return true;})()",
            )
            detail = selector("#pharmt-loo-detail")
            wait(
                lambda: js(
                    web, f"{detail}?.textContent.includes('Training ligands 1, 3')"
                ),
                "the held-out ligand evidence",
            )
            assert "Held-out source atoms 3, 4, 5" in js(web, f"{detail}.textContent")
            assert js(web, f"{selector('#pharmt-loo-select')}.hidden")
            mark("Leave-one-out round reopened")

            click(web, '[data-action="prepare_loo_pose"]')
            destination = '#pharmt-loo-poses [data-destination="window"]'
            wait(
                lambda: js(web, f"{selector(destination)}?.disabled === false"),
                "the prepared pose window destination",
            )
            click(web, destination)
            wait(
                lambda: any(record["state"] == "shown" for record in host.records()),
                "the independent pose window",
            )
            (record,) = host.records()
            child = host.get(record["id"])
            child_window = next(
                item
                for item in app.topLevelWidgets()
                if item.isVisible() and item.windowTitle().startswith(record["title"])
            )
            child_web = child_window.findChild(QWebEngineView)
            wait(lambda: rendered(child_web), "the independent Qt pose to render")
            assert js(child_web, "Boolean(document.querySelector('canvas'))")
            coordinates = puw.get_value(
                msm.get(child.molsys, coordinates=True), to_unit="nm"
            )
            np.testing.assert_allclose(
                coordinates, [[[0, 0, 0], [0.15, 0, 0], [0.3, 0, 0]]], atol=1e-12
            )
            workspace = view.addons.pharmacophoremt
            native = workspace.validation.inspect_last_leave_one_out_round(1)
            assert native["held_out_atom_indices"] == [3, 4, 5]
            assert (
                len(child.shapes.tags())
                == native["round"]["pharmacophore"].n_interaction_sites
            )
            assert view.molsys is None and view.shapes.tags() == ["unrelated"]
            assert child.widget is not view.widget and record["destination"] == "window"
            mark("Independent Qt ligand and hypothesis rendered")
            assert web.grab().save(str(outputs / "validation-panel.png"))
            assert child_web.grab().save(str(outputs / "held-out-pose.png"))
            child_window.close()
            wait(
                lambda: not host.records() and child.closed,
                "the held-out window disposal",
            )
            assert not view.closed

            downloaded = outputs / "downloaded-evidence.json"
            with patch.object(
                QFileDialog, "getSaveFileName", return_value=(str(downloaded), "")
            ):
                click(web, "#pharmt-export-validation-evidence")
                original = source.read_bytes()
                wait(
                    lambda: (
                        downloaded.is_file()
                        and downloaded.stat().st_size == len(original)
                    ),
                    "the Qt download to complete",
                )
            assert downloaded.read_bytes() == original
            mark("Qt downloaded the original evidence bytes")
            return {
                "qt": qVersion(),
                "platform": app.platformName(),
                "title": record["title"],
                "coordinates_nm": coordinates.tolist(),
                "source_atoms": native["held_out_atom_indices"],
                "hypothesis_sites": native["round"][
                    "pharmacophore"
                ].n_interaction_sites,
                "downloaded_bytes": len(original),
                "peak_rss_bytes": peak,
                "stages_seconds": stages,
            }

        try:
            if ownership_only:
                view.addons.enable("pharmacophoremt")
                view.set_structure(2)
                work = view.addons.pharmacophoremt
                replay = work.recipes.replay_file(recipe, paths={"source": source})
                assert replay["status"] == "replayed" and host.destinations == (
                    "window",
                )
                handle = work.scene.prepare_frame_scores(replay["result"])
                child = host.get(handle)
                assert isinstance(view.widget, QtViewChannel)
                assert isinstance(child.widget, QtViewChannel)
                assert child.widget is not view.widget
                host._show(handle, "window")
                assert host.records()[0]["state"] == "shown"
                child.set_structure(1)
                assert (
                    view.current_structure_index == 2
                    and child.current_structure_index == 1
                )
                scores = [
                    row["score"]
                    for row in child.addons.pharmacophoremt.screening.frame_score_report()[
                        "frames"
                    ]
                ]
                assert scores == [1, 0, 1]
                host.close(handle)
                assert child.closed and not host.records() and not view.closed
                return {
                    "qt": qVersion(),
                    "platform": app.platformName(),
                    "scores": scores,
                    "scope": "native ownership",
                }
            window.show()
            wait(lambda: rendered(web), "the parent Qt scene to render")
            mark("Parent Qt scene rendered")
            view.addons.enable("pharmacophoremt")
            if not validation_evidence:
                view.set_structure(2)
            view.shapes.add_sphere(
                center="[0, 0, 0] nm", radius="0.15 nm", tag="unrelated"
            )
            view.set_panel_mode("addons", expanded=True)
            wait(lambda: rendered(web), "the parent frame and controls to render")
            wait(
                lambda: js(
                    web,
                    "(() => {const b=[...document.querySelectorAll('button')].find(e=>e.textContent.trim()==='Add-ons'); if(!b) return false; b.click(); return true;})()",
                ),
                "the Add-ons card",
            )
            tab = "[data-molsysviewer-addon-workspace-tab=pharmacophoremt]"
            wait(
                lambda: js(web, f"Boolean({selector(tab)})"), "the PharmacophoreMT tab"
            )
            click(web, tab)
            wait(
                lambda: js(
                    web, "Boolean(document.querySelector('#pharmt-replay-file'))"
                ),
                "the recipe controls",
            )
            mark("PharmacophoreMT panel mounted")
            if validation_evidence:
                receipt = receive_validation()
                (outputs / "result.json").write_text(
                    json.dumps(receipt, indent=2), encoding="utf-8"
                )
                return receipt
            click(web, ".pharmt-task:has(> #pharmt-replay-file) > summary")
            upload(
                "#pharmt-replay-file",
                recipe.read_text(encoding="utf-8"),
                "trajectory.json",
            )
            replay = '[data-action="replay_recipe"]'
            wait(
                lambda: js(web, f"{selector(replay)}?.disabled === false"),
                "recipe admission",
            )
            mark("Trajectory recipe admitted")
            click(web, "#pharmt-replay-paths > summary")
            path = json.dumps(str(source))
            assert js(
                web,
                f"""(() => {{
                const location = document.querySelector('[data-replay-role="source"] input');
                location.value = {path};
                location.dispatchEvent(new Event('input'));
                return true;
            }})()""",
            )
            click(web, replay)

            def replay_ready():
                status, report = json.loads(
                    js(
                        web,
                        "JSON.stringify([document.querySelector('#pharmt-replay-status')?.textContent, "
                        "document.querySelector('#pharmt-replay-report')?.textContent])",
                    )
                )
                if status is None or report is None:
                    raise RuntimeError("The Qt panel detached during recipe replay.")
                if "Frame 1 · coverage 0" in report:
                    return True
                if status or (report and report != "Verifying recipe assets…"):
                    raise RuntimeError(
                        f"Qt rejected the trajectory recipe. {status}\n{report}"
                    )
                return False

            wait(replay_ready, "verified trajectory scores")
            mark("Trajectory recipe replayed")
            click(web, '[data-action="prepare_trajectory_view"]')
            wait(lambda: bool(host.records()), "the prepared child")
            handle = host.records()[0]["id"]
            button = '[data-trajectory-destination="window"]'
            wait(
                lambda: js(web, f"{selector(button)}?.disabled === false"),
                "the window destination",
            )
            click(web, button)
            wait(
                lambda: host.records()[0]["state"] == "shown",
                "the native result window",
            )
            child = host.get(handle)
            child_window = next(
                item
                for item in app.topLevelWidgets()
                if item.isVisible()
                and item.windowTitle().startswith("Scored structures")
            )
            child_web = child_window.findChild(QWebEngineView)
            wait(lambda: rendered(child_web), "the child Qt scene to render")
            card = '[data-molsysviewer-datacard^="pharmacophoremt:frame-scores:"]'
            svg = f"{card} svg:has(polyline)"
            wait(
                lambda: js(child_web, f"Boolean({selector(svg)})"),
                "the rendered child chart",
            )
            assert js(
                child_web,
                f"""(() => {{
                const svg = {selector(svg)};
                const xys = svg.querySelector('polyline').getAttribute('points').trim().split(/\\s+/)[1].split(',').map(Number);
                const point = svg.createSVGPoint();
                [point.x, point.y] = xys;
                const screen = point.matrixTransform(svg.getScreenCTM());
                svg.dispatchEvent(new MouseEvent('click', {{clientX:screen.x,clientY:screen.y,bubbles:true}}));
                return true;
            }})()""",
            )
            wait(
                lambda: child.current_structure_index == 1, "the independent frame seek"
            )
            slider = selector(f'{card} input[type="range"]')
            visual_structure = f"{slider}?.getAttribute('aria-valuetext')"
            wait(
                lambda: (
                    rendered(child_web)
                    and js(
                        child_web,
                        f"{visual_structure}?.startsWith('Structure 2 of 3; index 1;')",
                    )
                ),
                "the selected frame to render in the child chart",
            )
            child_label = js(child_web, visual_structure)
            mark("Chart sought the child frame")
            frames = child.addons.pharmacophoremt.screening.frame_score_report()[
                "frames"
            ]
            assert [row["score"] for row in frames] == [1, 0, 1]
            assert view.current_structure_index == 2 and view.shapes.tags() == [
                "unrelated"
            ]
            assert web.grab().save(str(outputs / "parent.png"))
            assert child_web.grab().save(str(outputs / "trajectory.png"))
            child_window.close()
            wait(lambda: not host.records(), "child window disposal")
            receipt = {
                "qt": qVersion(),
                "platform": app.platformName(),
                "source_frame": 2,
                "result_frame": 1,
                "visible_child_structure": child_label,
                "scores": [1, 0, 1],
                "peak_rss_bytes": peak,
                "stages_seconds": stages,
            }
            (outputs / "result.json").write_text(
                json.dumps(receipt, indent=2), encoding="utf-8"
            )
        finally:
            for record in host.records():
                host.close(record["id"])
            window.close()
            QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            app.processEvents()
        return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "recipe", type=Path, help="Trajectory recipe or retrospective evidence JSON"
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Trajectory H5MSM source or leave-one-out evidence JSON",
    )
    parser.add_argument("outputs", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--ownership-only", action="store_true")
    mode.add_argument("--validation-evidence", action="store_true")
    arguments = parser.parse_args()
    print(
        json.dumps(
            probe(
                arguments.recipe,
                arguments.source.resolve(),
                arguments.outputs,
                ownership_only=arguments.ownership_only,
                validation_evidence=arguments.validation_evidence,
            )
        )
    )
