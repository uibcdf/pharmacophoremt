"""Replay an addon trajectory recipe through a live native Qt result window."""

import argparse
import json
from pathlib import Path
from time import monotonic, sleep
from unittest.mock import patch

import molsysmt as msm
import molsysviewer.standalone_qt as qt
import psutil
from molsysviewer.standalone_qt import QtViewChannel
from PySide6.QtCore import QCoreApplication, QEvent, qVersion
from PySide6.QtWebEngineWidgets import QWebEngineView


def probe(recipe, source, outputs, *, ownership_only=False):
    system = msm.h5msm.read(str(source))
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
        deadline = started + 105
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
            click(web, ".pharmt-task:has(> #pharmt-replay-file) > summary")
            text = json.dumps(recipe.read_text(encoding="utf-8"))
            assert js(
                web,
                f"""(() => {{
                const input = document.querySelector('#pharmt-replay-file');
                const transfer = new DataTransfer();
                transfer.items.add(new File([{text}], 'trajectory.json', {{type:'application/json'}}));
                input.files = transfer.files;
                input.dispatchEvent(new Event('change'));
                return true;
            }})()""",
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
                and item.windowTitle().startswith("Pharmacophore trajectory")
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
    parser.add_argument("recipe", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("outputs", type=Path)
    parser.add_argument("--ownership-only", action="store_true")
    arguments = parser.parse_args()
    print(
        json.dumps(
            probe(
                arguments.recipe,
                arguments.source.resolve(),
                arguments.outputs,
                ownership_only=arguments.ownership_only,
            )
        )
    )
