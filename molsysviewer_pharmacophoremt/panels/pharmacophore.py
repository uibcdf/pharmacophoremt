"""PharmacophMT Pharmacophore panel widget — site list with render controls."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import molsysmt as msm
from molsysviewer.addons import AddonPanelWidget

from pharmacophoremt import pyunitwizard as puw

from ..runtime import ensure_runtime, record_event

_ESM = """
function render({ model, el }) {
  let state = {
    has_pharmacophore: false,
    payload_error: false,
    n_sites: 0,
    feature_counts: {},
    tag_prefix: "pharmt-site",
    status: "idle",
    error: null,
  };

  el.innerHTML = `
    <div class="pharmt-panel">
      <div class="pharmt-summary" id="pharmt-summary">
        <span class="pharmt-empty">No pharmacophore loaded.</span>
      </div>
      <div class="pharmt-actions">
        <button class="pharmt-btn pharmt-btn--primary" id="pharmt-render">Render</button>
        <button class="pharmt-btn pharmt-btn--secondary" id="pharmt-clear">Clear</button>
      </div>
      <div class="pharmt-status" id="pharmt-status"></div>
      <details open class="pharmt-task">
        <summary>Models and overlays</summary>
        <label>Open native JSON <input id="pharmt-file" type="file" accept=".json,application/json"></label>
        <label>Model revision <select id="pharmt-model"></select></label>
        <div class="pharmt-actions">
          <button data-action="show_model">Show</button>
          <button data-action="inspect_model">Inspect sites</button>
          <button data-action="save_model">Download JSON</button>
        </div>
        <pre id="pharmt-sites" aria-live="polite"></pre>
        <label>Overlay <select id="pharmt-overlay"></select></label>
        <div class="pharmt-actions">
          <button data-action="hide_overlay">Hide</button>
          <button data-action="show_overlay">Show overlay</button>
          <button data-action="remove_overlay">Remove overlay</button>
        </div>
      </details>
      <details class="pharmt-task">
        <summary>Add a site</summary>
        <label>Name <input id="pharmt-name" placeholder="Manual site"></label>
        <label>Feature
          <select id="pharmt-feature">
            <option>hb acceptor</option><option>hb donor</option>
            <option>hydrophobicity</option><option>aromatic ring</option>
            <option>positive charge</option><option>negative charge</option>
            <option>included volume</option><option>excluded volume</option>
            <option>halogen bond</option><option>cation-pi</option>
            <option>metal coordination</option>
          </select>
        </label>
        <label>Geometry
          <select id="pharmt-geometry">
            <option value="point">Point</option><option value="sphere">Sphere</option>
            <option value="sphere and vector">Sphere and vector</option>
            <option value="disk">Disk outline</option>
            <option value="cylinder">Cylinder</option>
            <option value="gaussian kernel">Gaussian kernel</option>
          </select>
        </label>
        <label><input type="checkbox" id="pharmt-anchor"> Use center of molecular selection</label>
        <label>Coordinates (x, y, z) <input id="pharmt-center" value="0, 0, 0"></label>
        <label data-geometry="endpoint">End coordinates <input id="pharmt-end" value="0, 0, 1"></label>
        <label>Length unit <select id="pharmt-unit"><option>angstrom</option><option>nm</option></select></label>
        <label data-geometry="radius">Radius <input id="pharmt-radius" type="number" min="0" step="any" value="1.5"></label>
        <label data-geometry="sigma">Sigma <input id="pharmt-sigma" type="number" min="0" step="any" value="1.5"></label>
        <label data-geometry="direction">Direction or normal (x, y, z) <input id="pharmt-direction" value="0, 0, 1"></label>
        <label><input type="checkbox" id="pharmt-extend"> Add to a new revision of selected model</label>
        <button data-action="add_site">Add site</button>
      </details>
      <details class="pharmt-task">
        <summary>Build and evaluate</summary>
        <label>MolSysMT atom selection <input id="pharmt-selection" placeholder="Use active selection"></label>
        <label>Chemical state
          <select id="pharmt-state"><option value="reference">Reference</option><option value="structure">Associated with frame</option></select>
        </label>
        <label>Explicit state index <input id="pharmt-state-index" type="number" min="0" step="1" placeholder="Optional"></label>
        <div class="pharmt-actions">
          <button data-action="review_build">Review ligand query</button>
          <button data-action="review_evaluate">Review placed pose</button>
          <button data-action="inspect_chemistry">Inspect chemistry</button>
          <button data-action="confirm_source" disabled>Run reviewed operation</button>
        </div>
        <details class="pharmt-task">
          <summary>Receptor donor and aromatic projections</summary>
          <label>Donor offsets <input id="pharmt-donor-offsets" value="2.8 angstrom"></label>
          <label>Aromatic offsets <input id="pharmt-aromatic-offsets" value="3.5 angstrom"></label>
          <label>Matching radius <input id="pharmt-projection-radius" value="1.5 angstrom"></label>
          <label>Maximum hypotheses <input id="pharmt-max-models" type="number" min="0" max="50" step="1" value="4"></label>
          <button data-action="review_receptor">Review receptor region</button>
        </details>
        <details class="pharmt-task">
          <summary>Complex from stored observations</summary>
          <label>Names of stored MolSysMT analyses <input id="pharmt-interaction-names" placeholder="Separate names with commas"></label>
          <button data-action="review_complex">Review complex model</button>
        </details>
        <pre id="pharmt-result" aria-live="polite"></pre>
        <textarea id="pharmt-recipe" rows="4" readonly aria-label="Python recipe" hidden></textarea>
      </details>
      <details class="pharmt-task">
        <summary>Compare models</summary>
        <label>Candidate <select id="pharmt-candidate"></select></label>
        <label><input type="checkbox" id="pharmt-shared-frame"> Both models use the same frame</label>
        <button data-action="compare_models">Compare with selected model</button>
        <pre id="pharmt-comparison" aria-live="polite"></pre>
      </details>
      <details class="pharmt-task">
        <summary>Curate a variant</summary>
        <label>Site index <input id="pharmt-site-index" type="number" min="0" step="1" value="0"></label>
        <label>New radius (nm) <input id="pharmt-edit-radius" type="number" min="0" step="any"></label>
        <label>New weight <input id="pharmt-edit-weight" type="number" min="0" step="any"></label>
        <label>Essential <select id="pharmt-essential">
          <option value="">Keep</option><option value="true">Yes</option><option value="false">No</option>
        </select></label>
        <button data-action="edit_model">Create variant</button>
      </details>
      <details class="pharmt-task">
        <summary>Saved screening runs</summary>
        <label>Run <select id="pharmt-run"></select></label>
        <button data-action="inspect_saved">View saved progress</button>
        <p id="pharmt-run-help">Use Python inspect_saved after the writer closes to attach a run.</p>
        <pre id="pharmt-progress" aria-live="polite"></pre>
      </details>
      <p id="pharmt-work-status" role="status"></p>
    </div>
  `;

  const summaryEl  = el.querySelector("#pharmt-summary");
  const renderBtn  = el.querySelector("#pharmt-render");
  const clearBtn   = el.querySelector("#pharmt-clear");
  const statusEl   = el.querySelector("#pharmt-status");

  function buildSummaryHtml(counts) {
    const entries = Object.entries(counts);
    if (entries.length === 0) return '<span class="pharmt-empty">No interaction sites.</span>';
    const rows = document.createDocumentFragment();
    for (const [feature, count] of entries) {
      const row = document.createElement("div");
      row.className = "pharmt-row";
      row.textContent = feature + ": " + count;
      rows.append(row);
    }
    return rows;
  }

  function applyState(s) {
    state = { ...state, ...s };

    if (!state.has_pharmacophore) {
      summaryEl.innerHTML = '<span class="pharmt-empty">No pharmacophore loaded.</span>';
    } else if (state.payload_error) {
      summaryEl.innerHTML = '<span class="pharmt-empty">Unable to read pharmacophore.</span>';
    } else {
      const rows = buildSummaryHtml(state.feature_counts);
      summaryEl.textContent = "";
      if (typeof rows === "string") summaryEl.textContent = "No interaction sites.";
      else summaryEl.append(rows);
    }

    renderBtn.disabled = state.status === "rendering" || state.n_sites === 0;
    renderBtn.textContent = state.status === "rendering" ? "Rendering…" : "Render";

    if (state.status === "done") {
      statusEl.textContent = "Rendered.";
      statusEl.className = "pharmt-status pharmt-status--ok";
    } else if (state.status === "error" && state.error) {
      statusEl.textContent = "Error: " + state.error;
      statusEl.className = "pharmt-status pharmt-status--error";
    } else if (state.status === "rendering") {
      statusEl.textContent = "Rendering…";
      statusEl.className = "pharmt-status pharmt-status--busy";
    } else {
      statusEl.textContent = "";
      statusEl.className = "pharmt-status";
    }
  }

  function onRender() {
    model.send({ type: "action", id: "render_pharmacophore", payload: {} });
  }

  function onClear() {
    model.send({ type: "action", id: "clear_pharmacophore", payload: {} });
  }

  const find = (id) => el.querySelector("#pharmt-" + id);
  const value = (id) => find(id).value;
  const optional = (id) => value(id) === "" ? null : Number(value(id));
  const confirm = el.querySelector('[data-action="confirm_source"]');
  let reviewToken = null;
  let reviewRequest = 0;
  let mounted = true;
  const actions = new AbortController();
  const listen = { signal: actions.signal };
  const sourceFields = () => ({
    selection: value("selection").trim() || null,
    chemical_state: optional("state-index") ?? value("state"),
  });

  function fill(selector, rows, chosen) {
    const select = find(selector);
    const current = chosen ?? select.value;
    select.replaceChildren(new Option("Choose " + selector, ""));
    for (const row of rows) select.add(new Option(row.label, row.id));
    if (rows.some(row => row.id === current)) select.value = current;
  }

  function onState(msg) {
    if (msg?.type === "state") applyState(msg.state);
    if (msg?.type !== "phmt-workspace") return;
    fill("model", msg.models, msg.selected);
    fill("candidate", msg.models);
    fill("overlay", msg.overlays, msg.overlay);
    fill("run", msg.runs);
    if (msg.message !== undefined) find("work-status").textContent = msg.message;
    if (msg.result !== undefined) find("result").textContent = msg.result;
    if (msg.sites !== undefined) find("sites").textContent = msg.sites;
    if (msg.progress !== undefined) find("progress").textContent = msg.progress;
    if (msg.comparison !== undefined) find("comparison").textContent = msg.comparison;
    if (msg.recipe !== undefined) {
      find("recipe").value = msg.recipe;
      find("recipe").hidden = !msg.recipe;
    }
    if (msg.review !== undefined && (msg.review_request === undefined || msg.review_request === reviewRequest)) {
      reviewToken = msg.review;
      confirm.disabled = !reviewToken;
    }
    if (msg.download) {
      const url = URL.createObjectURL(new Blob([msg.download], { type: "application/json" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = "pharmacophore.json";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  }

  function showGeometry() {
    const geo = value("geometry");
    for (const label of el.querySelectorAll("[data-geometry]")) {
      const field = label.dataset.geometry;
      label.hidden = !(
        (field === "radius" && ["sphere", "sphere and vector", "disk", "cylinder"].includes(geo))
        || (field === "endpoint" && geo === "cylinder")
        || (field === "sigma" && geo === "gaussian kernel")
        || (field === "direction" && ["disk", "sphere and vector"].includes(geo))
      );
    }
    find("anchor").disabled = geo === "cylinder";
    find("center").disabled = find("anchor").checked && geo !== "cylinder";
  }
  find("geometry").addEventListener("change", showGeometry, listen);
  find("anchor").addEventListener("change", showGeometry, listen);
  const reviewTasks = ["review_build", "review_evaluate", "review_receptor", "review_complex"];
  for (const id of ["selection", "state", "state-index", "model",
    "donor-offsets", "aromatic-offsets", "projection-radius", "max-models", "interaction-names"]) {
    find(id).addEventListener("input", () => {
      reviewRequest += 1;
      confirm.disabled = true;
      reviewToken = null;
    }, listen);
  }
  const send = (id, payload) => model.send({ type: "action", id, payload });
  find("file").addEventListener("change", async () => {
    const file = find("file").files[0];
    if (!file) return;
    if (file.size > 1024 * 1024) {
      find("work-status").textContent = "Use Python to open native files larger than 1 MiB.";
    } else {
      try {
        const text = await file.text();
        if (mounted) send("open_model", { text });
      } catch (error) {
        if (mounted) find("work-status").textContent = String(error);
      }
    }
    if (mounted) find("file").value = "";
  }, listen);
  for (const button of el.querySelectorAll("[data-action]")) {
    button.addEventListener("click", () => {
      const id = button.dataset.action;
      const payload = {
        model_id: value("model") || null, overlay_id: value("overlay") || null,
        run_id: value("run") || null,
      };
      if (reviewTasks.includes(id) || id === "inspect_chemistry")
        Object.assign(payload, sourceFields());
      if (reviewTasks.includes(id)) {
        payload.review_request = ++reviewRequest;
        reviewToken = null;
        confirm.disabled = true;
      }
      if (id === "review_receptor") Object.assign(payload, {
        donor_distances: value("donor-offsets").split(",").map(x => x.trim()),
        aromatic_distances: value("aromatic-offsets").split(",").map(x => x.trim()),
        radius: value("projection-radius").trim(),
        max_hypotheses: optional("max-models"),
      });
      if (id === "review_complex") payload.interaction_names =
        value("interaction-names").split(",").map(x => x.trim()).filter(Boolean);
      if (id === "compare_models") Object.assign(payload, {
        candidate: value("candidate"), shared_frame: find("shared-frame").checked,
      });
      if (id === "confirm_source") {
        payload.review = reviewToken;
        confirm.disabled = true;
        reviewToken = null;
      }
      if (id === "add_site") Object.assign(payload, sourceFields(), {
        name: value("name").trim() || null, geometry: value("geometry"), feature: value("feature"),
        anchor: find("anchor").checked && !find("anchor").disabled,
        extend: find("extend").checked, center: value("center"), end: value("end"),
        direction: value("direction"), unit: value("unit"),
        radius: optional("radius"), sigma: optional("sigma"),
      });
      if (id === "edit_model") Object.assign(payload, {
        site_index: optional("site-index"), radius: optional("edit-radius"),
        weight: optional("edit-weight"), essential: value("essential") || null,
      });
      send(id, payload);
    }, listen);
  }
  showGeometry();
  renderBtn.addEventListener("click", onRender);
  clearBtn.addEventListener("click", onClear);
  model.on("msg:custom", onState);

  model.send({ type: "action", id: "refresh_pharmacophore", payload: {} });
  applyState(state);
  return () => {
    mounted = false;
    actions.abort();
    model.off("msg:custom", onState);
    renderBtn.removeEventListener("click", onRender);
    clearBtn.removeEventListener("click", onClear);
  };
}
export default { render };
"""

_CSS = """
.pharmt-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px;
  font-size: 13px;
  font-family: sans-serif;
}
.pharmt-summary {
  min-height: 36px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.pharmt-empty {
  font-size: 11px;
  opacity: 0.5;
  font-style: italic;
}
.pharmt-row {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
}
.pharmt-feat {
  text-transform: capitalize;
  opacity: 0.8;
}
.pharmt-count {
  font-weight: 600;
}
.pharmt-actions {
  display: flex;
  gap: 6px;
}
.pharmt-btn {
  padding: 5px 10px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}
.pharmt-btn--primary {
  background: #3a7bd5;
  color: #fff;
}
.pharmt-btn--secondary {
  background: transparent;
  border: 1px solid #555;
  color: inherit;
}
.pharmt-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
.pharmt-status {
  font-size: 11px;
  min-height: 16px;
}
.pharmt-status--ok    { color: #4caf50; }
.pharmt-status--error { color: #f44336; }
.pharmt-status--busy  { opacity: 0.7; }
.pharmt-panel .pharmt-task { border-top: 1px solid currentColor; padding: 6px 0; }
.pharmt-panel .pharmt-task summary { cursor: pointer; font-weight: 600; }
.pharmt-panel .pharmt-task label { display: block; margin: 5px 0; }
.pharmt-panel .pharmt-task [hidden] { display: none; }
.pharmt-panel .pharmt-actions { flex-wrap: wrap; }
.pharmt-panel .pharmt-task :is(button, select, input, textarea) {
  font: inherit;
  color: inherit;
  color-scheme: light dark;
  border: 1px solid color-mix(in srgb, currentColor 28%, transparent);
  border-radius: 4px;
  padding: 3px 6px;
  background: color-mix(in srgb, currentColor 5%, transparent);
  max-width: 100%;
  box-sizing: border-box;
}
.pharmt-panel .pharmt-task button { cursor: pointer; }
.pharmt-panel .pharmt-task button:disabled { opacity: 0.5; cursor: default; }
.pharmt-panel .pharmt-task :focus-visible { outline: 2px solid #498deb; outline-offset: 2px; }
.pharmt-panel textarea { width: 100%; }
.pharmt-panel pre { font: inherit; white-space: pre-wrap; overflow-wrap: anywhere; }
"""


class PharmacophMTPharmacophorePanel(AddonPanelWidget):
    _esm: str = _ESM
    _css: str = _CSS
    read_only_actions = ("refresh_pharmacophore", "inspect_model", "inspect_saved")

    def on_mount(self, view: Any) -> None:
        runtime = ensure_runtime(view)
        self.push_state(self._build_state(runtime))
        view.addons.pharmacophoremt._panels.add(self)

    def on_unmount(self, view: Any) -> None:
        view.addons.pharmacophoremt._panels.discard(self)
        self._review = None

    def handle_action(self, view: Any, action_id: str, payload: dict) -> None:
        runtime = ensure_runtime(view)

        if action_id == "refresh_pharmacophore":
            self.push_state(self._build_state(runtime))
            self._refresh_workspace(view.addons.pharmacophoremt)

        elif action_id == "render_pharmacophore":
            if runtime.pharmacophore is None:
                self.push_state(
                    {
                        **self._build_state(runtime),
                        "status": "error",
                        "error": "No pharmacophore attached.",
                    }
                )
                return
            self.push_state({**self._build_state(runtime), "status": "rendering"})
            try:
                from ..render import render_pharmacophore_elements

                result = render_pharmacophore_elements(
                    view,
                    runtime.pharmacophore,
                    tag_prefix=runtime.tag_prefix,
                    skip_digestion=True,
                )
                record_event(
                    view, "panel_render_pharmacophore", n_rendered=result["n_rendered"]
                )
                self.push_state({**self._build_state(runtime), "status": "done"})
            except Exception as exc:
                self.push_state(
                    {**self._build_state(runtime), "status": "error", "error": str(exc)}
                )

        elif action_id == "clear_pharmacophore":
            try:
                from ..render import clear_pharmacophore_elements

                clear_pharmacophore_elements(view)
            except Exception as exc:
                self.push_state(
                    {**self._build_state(runtime), "status": "error", "error": str(exc)}
                )
                return
            record_event(view, "panel_clear_pharmacophore")
            self.push_state(self._build_state(runtime))

        else:
            self._workspace_action(view, action_id, payload)

    def _refresh_workspace(self, workspace, **state):
        models = [
            {
                "id": key,
                "label": f"{model.name or 'Untitled'} · {model.n_interaction_sites} sites",
            }
            for key, model in workspace._models.items()
        ]
        overlays = [
            {"id": key, "label": overlay["name"]}
            for key, overlay in workspace._overlays.items()
        ]
        runs = [
            {"id": key, "label": run["label"]}
            for key, run in workspace._saved_runs.items()
        ]
        self.send(
            {
                "type": "phmt-workspace",
                "models": models,
                "overlays": overlays,
                "runs": runs,
                **state,
            }
        )

    def _workspace_action(self, view, action, values):
        workspace = view.addons.pharmacophoremt
        try:
            self._perform(view, workspace, action, values)
        except Exception as exc:
            self._refresh_workspace(workspace, message=str(exc)[:1000], review=None)

    def _perform(self, view, workspace, action, values):
        model_id = values.get("model_id")
        overlay = values.get("overlay_id")
        state = {}
        if action == "open_model":
            text = values["text"]
            if not isinstance(text, str) or len(text.encode("utf-8")) > 1024 * 1024:
                raise ValueError(
                    "Open a native JSON file of up to 1 MiB here, or use Python."
                )
            model_id = workspace.models.import_json(text)
            state = self._shown(workspace, model_id)
        elif action == "show_model":
            workspace.scene.show(self._selected(model_id))
            state = self._shown(workspace, model_id)
        elif action == "inspect_model":
            summary = workspace.models.describe(self._selected(model_id))
            sites = [
                f"{index}. {', '.join(site['features'])} · {site['shape']} · "
                f"{'essential' if site['essential'] else 'optional'} · weight {site['weight']:g}"
                for index, site in enumerate(summary["sites"][:30])
            ]
            if summary["n_sites"] > len(sites):
                sites.append(
                    f"Showing {len(sites)} of {summary['n_sites']} sites. Use Python for the full model."
                )
            state = {"sites": "\n".join(sites) if sites else "No interaction sites."}
        elif action == "inspect_saved":
            run = workspace._saved_runs[self._selected(values.get("run_id"))]
            progress = run["progress"]
            counts = progress["counts"]
            rows = [
                f"Saved run {progress['run_id']}",
                f"{counts['committed_work']} of {counts['declared_work']} confirmed",
                f"{counts['matched_work']} matched · {counts['not_matched_work']} not matched",
                f"{counts['failed_work']} failed · {counts['pending_work']} pending",
            ]
            if run["first_items"]:
                rows.append("First work items in manifest order")
                rows.extend(row["work_key"] for row in run["first_items"])
            state = {"progress": "\n".join(rows)}
        elif action == "compare_models":
            if values["shared_frame"] is not True:
                raise ValueError(
                    "Confirm the two models use the same coordinate frame."
                )
            report = workspace.models.compare(
                self._selected(model_id),
                self._selected(values["candidate"]),
            )
            state = {
                "comparison": f"Center overlap {report['similarity']:.3f} · {report['n_matches']} paired sites\n"
                f"Unpaired reference sites: {report['unmatched_site_indices'][:20]}\n"
                f"Unpaired candidate sites: {report['unmatched_other_site_indices'][:20]}"
            }
        elif action == "inspect_chemistry":
            report = workspace.modeler.inspect_source(
                selection=values["selection"],
                chemical_state=values["chemical_state"],
            )
            states = "\n".join(
                f"{field}: {record['status']}"
                for field, record in report["fields"].items()
            )
            state = {
                "result": f"Frame {report['structure_index']} · state {report['chemical_state_index']}"
                f" ({report['chemical_state_status']})\n{states}",
                "review": None,
                "recipe": "",
            }
        elif action in {"hide_overlay", "show_overlay", "remove_overlay"}:
            overlay = self._selected(overlay)
            if action == "remove_overlay":
                workspace.scene.remove(overlay)
            else:
                workspace.scene.set_visible(overlay, action == "show_overlay")
        elif action == "save_model":
            text = workspace.models.export_json(self._selected(model_id))
            if len(text.encode("utf-8")) > 1024 * 1024:
                raise ValueError("Use Python to export this model.")
            state = {"download": text}
        elif action == "add_site":
            model_id = self._add_site(workspace, values)
            workspace.scene.show(model_id)
            state = self._shown(workspace, model_id)
        elif action == "edit_model":
            edit = {
                "site_indices": values["site_index"],
                "weight": values["weight"],
                "essential": {"true": True, "false": False, None: None}[
                    values["essential"]
                ],
                "radius": None
                if values["radius"] is None
                else puw.quantity(values["radius"], "nm"),
            }
            model_id = workspace.models.edit(self._selected(model_id), **edit)
            workspace.scene.show(model_id)
            state = self._shown(workspace, model_id)
        elif action in {
            "review_build",
            "review_evaluate",
            "review_receptor",
            "review_complex",
        }:
            return self._review_source(view, workspace, action, values)
        elif action == "confirm_source":
            return self._confirm_source(workspace, values)
        else:
            return
        self._refresh_workspace(workspace, **{"message": "", **state})

    @staticmethod
    def _selected(key):
        if not key:
            raise ValueError("Choose a model or overlay first.")
        return key

    @staticmethod
    def _vector(text):
        components = [float(part) for part in text.replace(",", " ").split()]
        if len(components) != 3:
            raise ValueError("Enter three vector components.")
        return components

    @classmethod
    def _add_site(cls, workspace, values):
        geometry = values["geometry"]
        unit = values["unit"]
        parameters = {}
        if geometry in {"sphere", "sphere and vector", "disk", "cylinder"}:
            parameters["radius"] = puw.quantity(values["radius"], unit)
        if geometry == "gaussian kernel":
            parameters["sigma"] = puw.quantity(values["sigma"], unit)
        if geometry in {"sphere and vector", "disk"}:
            direction_field = "normal" if geometry == "disk" else "direction"
            parameters[direction_field] = cls._vector(values["direction"])
        if values["anchor"]:
            selection = values["selection"]
            if selection is None:
                active = workspace._view().active_selection
                if active is None or not active.atom_indices:
                    raise ValueError(
                        "Select anchor atoms in the view or enter a MolSysMT selection."
                    )
                selection = active.atom_indices
            parameters["selection"] = selection
            parameters["chemical_state"] = values["chemical_state"]
        elif geometry == "cylinder":
            parameters["start"] = puw.quantity(cls._vector(values["center"]), unit)
            parameters["end"] = puw.quantity(cls._vector(values["end"]), unit)
        else:
            location = "position" if geometry == "point" else "center"
            parameters[location] = puw.quantity(cls._vector(values["center"]), unit)
        model_id = cls._selected(values["model_id"]) if values["extend"] else None
        return workspace.models.add_site(
            geometry,
            values["feature"],
            name=values["name"],
            model_id=model_id,
            **parameters,
        )

    @staticmethod
    def _shown(workspace, key):
        overlay = workspace._overlays[key]
        profiles = sorted({record["profile"] for record in overlay["records"]})
        message = (
            "Display: " + ", ".join(profiles) if profiles else "No displayed sites."
        )
        if overlay["omitted"]:
            message += f" {len(overlay['omitted'])} sites have no display profile."
        return {"selected": key, "overlay": key, "message": message}

    def _review_source(self, view, workspace, action, values):
        model_id = values["model_id"]
        if action == "review_evaluate":
            workspace._model(self._selected(model_id))

        def resolve(source, selection, frame, state):
            atoms = msm.select(
                source,
                selection=selection,
                structure_indices=[frame],
                chemical_state=state,
            )
            if len(atoms) == 0:
                raise ValueError("The selection contains no atoms.")
            return [int(atom) for atom in atoms], frame

        chemical_state = values["chemical_state"]
        selection, frame = workspace._read(
            resolve, None, values["selection"], None, chemical_state
        )
        projection = {}
        if action == "review_receptor":
            projection = {
                key: values[key]
                for key in (
                    "donor_distances",
                    "aromatic_distances",
                    "radius",
                    "max_hypotheses",
                )
            }
            budget = projection["max_hypotheses"]
            if type(budget) is not int or not 0 <= budget <= 50:
                raise ValueError(
                    "Choose 0–50 hypotheses here or use Python for a larger enumeration."
                )
        elif action == "review_complex":
            names = values["interaction_names"]
            if not names:
                raise ValueError(
                    "Enter the names of interaction analyses stored on the view's MolSys."
                )
            projection = {"interaction_names": names}
        token = uuid4().hex
        self._review = (
            token,
            workspace._source_key(),
            action,
            model_id,
            selection,
            frame,
            chemical_state,
            projection,
        )
        indices = ", ".join(map(str, selection[:12]))
        suffix = ", …" if len(selection) > 12 else ""
        result = f"Frame {frame} · chemical state {chemical_state} · {len(selection)} atoms ({indices}{suffix})"
        if action == "review_receptor":
            result += (
                f"\nDonor offsets {projection['donor_distances']} · "
                f"aromatic offsets {projection['aromatic_distances']} · "
                f"radius {projection['radius']} · budget {projection['max_hypotheses']}"
            )
        elif action == "review_complex":
            result += "\nStored analyses: " + ", ".join(projection["interaction_names"])
        self._refresh_workspace(
            workspace,
            result=result,
            review=token,
            recipe="",
            review_request=values.get("review_request"),
        )

    def _confirm_source(self, workspace, values):
        review = getattr(self, "_review", None)
        self._review = None
        if (
            not review
            or values["review"] != review[0]
            or workspace._source_key() != review[1]
        ):
            raise ValueError(
                "Review the current system, frame and selection before running."
            )
        _, _, action, model_id, selection, frame, chemical_state, projection = review
        options = {
            "selection": selection,
            "structure_index": frame,
            "chemical_state": chemical_state,
        }
        if action in {"review_build", "review_complex"}:
            operation = "from_complex" if action == "review_complex" else "from_ligand"
            options.update(projection)
            builder = getattr(workspace.modeler, operation)
            query = builder(**options)
            model_id = workspace.models.add(query)
            recipe = (
                "ph = view.addons.pharmacophoremt\n"
                f"query = ph.modeler.{operation}(**{options!r})\n"
                "query_id = ph.models.add(query)\nph.scene.show(query_id)"
            )
            self._refresh_workspace(
                workspace,
                selected=model_id,
                result=f"Query with {query.n_interaction_sites} sites.",
                recipe=recipe,
                review=None,
            )
            workspace.scene.show(model_id)
            self._refresh_workspace(workspace, **self._shown(workspace, model_id))
        elif action == "review_receptor":
            options.update(projection)
            report = workspace.modeler.from_receptor(**options)
            revisions = [workspace.models.add(model) for model in report["models"]]
            enumerated = report["report"]["enumeration"]
            result = (
                f"{len(revisions)} hypotheses · {enumerated['total_possible']} possible · "
                f"{'complete' if report['complete'] else 'incomplete enumeration'}"
            )
            recipe = (
                "ph = view.addons.pharmacophoremt\n"
                f"report = ph.modeler.from_receptor(**{options!r})"
            )
            self._refresh_workspace(
                workspace, result=result, review=None, recipe=recipe
            )
            if revisions:
                workspace.scene.show(revisions[0])
                self._refresh_workspace(
                    workspace, **self._shown(workspace, revisions[0])
                )
        else:
            report = workspace.screening.evaluate(model_id, **options)
            assignments = "\n".join(
                f"Site {entry['site_index']}: atoms {entry['atom_indices']}"
                for entry in report["assignments"][:20]
            )
            missing = report["missing_essential_sites"]
            clashes = report["excluded_volume_clashes"]
            result = (
                f"{report['status']} · fit {report['fit_value']}\n"
                f"Missing essential sites: {missing[:20]}\n"
                f"Exclusion clashes: {clashes[:20]}\n{assignments}"
            )
            recipe = (
                "ph = view.addons.pharmacophoremt\n"
                f"report = ph.screening.evaluate({model_id!r}, **{options!r})"
            )
            self._refresh_workspace(
                workspace, result=result, review=None, recipe=recipe
            )

    @staticmethod
    def _build_state(runtime: Any) -> dict:
        if runtime.pharmacophore is not None:
            try:
                from ..payloads import pharmacophore_payload

                payload = pharmacophore_payload(runtime.pharmacophore)
                return {
                    "has_pharmacophore": True,
                    "payload_error": False,
                    "n_sites": payload["n_sites"],
                    "feature_counts": payload["feature_counts"],
                    "tag_prefix": runtime.tag_prefix,
                    "status": "idle",
                    "error": None,
                }
            except Exception as exc:
                return {
                    "has_pharmacophore": True,
                    "payload_error": True,
                    "n_sites": 0,
                    "feature_counts": {},
                    "tag_prefix": runtime.tag_prefix,
                    "status": "error",
                    "error": str(exc),
                }
        return {
            "has_pharmacophore": False,
            "payload_error": False,
            "n_sites": 0,
            "feature_counts": {},
            "tag_prefix": runtime.tag_prefix,
            "status": "idle",
            "error": None,
        }
