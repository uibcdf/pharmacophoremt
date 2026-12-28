"""PharmacophoreMT task panels for the MolSysViewer Add-ons workspace."""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
from typing import Any
from uuid import uuid4

import molsysmt as msm
from molsysviewer.addons import AddonPanelWidget
from pyunitwizard.record import RecordError

from pharmacophoremt import pyunitwizard as puw
from pharmacophoremt.modeler import LigandBasedModeler
from pharmacophoremt.screening import PoseEvaluator
from pharmacophoremt_results import canonical_json

from .. import source_recipes
from ..recipes import _ranking_presentation
from ..render import DEFAULT_SITE_ALPHA
from ..runtime import ensure_runtime, record_event
from ..workspace import (
    _PLACED_EVIDENCE_FIELDS,
    _ligand_selections,
    _loo_round_label,
    _saved_pose_label,
)

_CONSENSUS_LABELS = {
    "aligned": "Aligned to the first ligand",
    "aligned_cliques": "Aligned, alternative hypotheses",
    "rigid": "Rigid consensus",
}
_COMPARISON_INPUT_BYTES = 256 * 1024
_COMPARISON_RUN_BYTES = 8 * 1024**2
_COMPARISON_ITEMS = 256
_NATIVE_JSON_MIB = 4
_NATIVE_JSON_BYTES = _NATIVE_JSON_MIB * 1024**2
_PROJECT_RUN_BYTES = 8 * 1024**2
_PROJECT_SESSION_BYTES = 32 * 1024**2
_SAVED_WORK_PAGE_SIZE = 20
_EVIDENCE_PAGE_SIZE = 20
_PLACED_EVIDENCE_ACTIONS = {
    "page_placed_evidence",
    "show_placed_query",
    "focus_placed_site",
    "select_placed_atoms",
}
_MODEL_COMPARISON_ACTIONS = {
    "compare_models",
    "page_model_comparison",
    "show_comparison_model",
    "focus_comparison_site",
}
_SAVED_WORK_ACTIONS = {
    "page_saved_work",
    "rank_saved_work",
    "plot_saved_work",
    "inspect_saved_work",
    "inspect_ranked_work",
    "prepare_saved_pose",
}
_COMPARED_WORK_ACTIONS = {"inspect_compared_work", "prepare_compared_pose"}
_LOO_ACTIONS = {
    "plot_loo_rounds",
    "inspect_loo_round",
    "select_loo_ligand",
    "page_loo_evidence",
    "prepare_loo_pose",
}
_VALIDATION_FILE_ACTIONS = {"export_validation_evidence", "open_validation_evidence"}
_RECIPE_ACTIONS = {
    "replay_recipe",
    "inspect_replayed_ranked_work",
    "plot_replayed_ranking",
    "prepare_replayed_pose",
    "show_replayed_model",
}
_LOO_OPTIONS = {
    "consensus_method": "aligned_cliques",
    "max_graph_nodes": 64,
    "max_cliques": 128,
    "max_combinations": 256,
}


def _evidence_window(records, offset):
    if type(offset) is not int or not 0 <= offset < max(1, len(records)):
        raise ValueError("Choose an available evidence page.")
    rows = records[offset : offset + _EVIDENCE_PAGE_SIZE]
    end = offset + len(rows)
    return rows, {
        "offset": offset,
        "total": len(records),
        "previous_offset": max(0, offset - _EVIDENCE_PAGE_SIZE) if offset else None,
        "next_offset": end if end < len(records) else None,
    }


def _length_nm(record, *, field=None):
    quantity = puw.QuantityRecord.from_dict(record).to_quantity(
        field=field, unit="nm", dimensionality={"[L]": 1}
    )
    return float(puw.get_value(quantity, to_unit="nm"))


def _saved_seed_lines(result):
    """Describe a saved rigid search without evaluating or ranking it again."""
    search = result.get("search")
    if (
        not isinstance(search, dict)
        or search.get("method") != "rigid_triplet_seed_hit@1"
    ):
        return []
    counts = ("n_trials", "max_trials", "n_pruned", "n_proposals", "n_fitted")
    if not all(type(search.get(k)) is int and search[k] >= 0 for k in counts):
        return ["Search counts unavailable in this record."]
    lines = [
        f"Seed trials {search['n_trials']} of {search['max_trials']} · "
        f"{search['n_pruned']} pruned · {search['n_proposals']} proposals · "
        f"{search['n_fitted']} fitted"
    ]
    if search.get("termination") == "hit_found":
        lines.append("Search stopped at the first match.")
    elif search.get("enumeration_complete") is True:
        lines.append("All candidate seeds checked.")
    if result.get("pose_evaluated") is False:
        lines.append("No pose was fitted. Pose coverage is unavailable.")
        return lines

    assignments = result.get("assignments")
    if not isinstance(assignments, list):
        return lines
    lines.append(
        f"Assigned sites {len(assignments)} · coverage {result['fit_value']:g}"
    )
    if missing := result.get("missing_essential_sites"):
        preview, _ = _evidence_window(missing, 0)
        lines.append(f"Missing essential sites · {preview} ({len(missing)} total)")
    if clashes := result.get("excluded_volume_clashes"):
        lines.append(f"Exclusion clashes · {len(clashes)}")
    preview, _ = _evidence_window(assignments, 0)
    for item in preview:
        distance = _length_nm(item["distance"], field="distance")
        lines.append(
            f"Site {item['site_index']} · {item['feature']} · "
            f"atoms {item['atom_indices']} · {distance:.5g} nm"
        )
    if len(assignments) > len(preview):
        lines.append(
            f"Showing the first {len(preview)} assignments. Export JSONL for all sites."
        )
    return lines


_ESM = """
function render({ model, el }) {
  const page = "__PHARMT_PAGE__";
  const nativeJsonMiB = __NATIVE_JSON_MIB__;
  const nativeJsonBytes = nativeJsonMiB * 1024 ** 2;
  let state = {
    has_pharmacophore: false,
    payload_error: false,
    n_sites: 0,
    feature_counts: {},
    tag_prefix: "pharmt-site",
    status: "idle",
    error: null,
  };

  function evidenceMarkup(prefix, summary, groupLabel, interactive = true) {
    return `
        <details id="pharmt-${prefix}-evidence" hidden>
          <summary>${summary}</summary>
          <p id="pharmt-${prefix}-outcome"></p>
          ${interactive ? `<button id="pharmt-show-${prefix}-query">Show evaluated query</button>` : ""}
          <label for="pharmt-${prefix}-group">${groupLabel}</label>
          <select id="pharmt-${prefix}-group">
            <option value="assignments">Assignments</option>
            <option value="missing">Missing essential sites</option>
            <option value="clashes">Exclusion clashes</option>
          </select>
          <div id="pharmt-${prefix}-table" class="pharmt-comparison-table"></div>
          <div class="pharmt-actions">
            <button id="pharmt-${prefix}-previous">Previous evidence rows</button>
            <span id="pharmt-${prefix}-range" aria-live="polite"></span>
            <button id="pharmt-${prefix}-next">Next evidence rows</button>
          </div>
          <p id="pharmt-${prefix}-status" role="status"></p>
        </details>`;
  }

  function comparedSamplesMarkup(prefix) {
    return `
          <details id="pharmt-${prefix}-samples" hidden>
            <summary>Inspect original samples</summary>
            <div id="pharmt-${prefix}-table" class="pharmt-comparison-table"></div>
            <div class="pharmt-actions">
              <button id="pharmt-${prefix}-prev">Previous samples</button>
              <span id="pharmt-${prefix}-range" aria-live="polite"></span>
              <button id="pharmt-${prefix}-next">Next samples</button>
            </div>
            <pre id="pharmt-${prefix}-detail" aria-live="polite"></pre>
            <p id="pharmt-${prefix}-pose-status" role="status"></p>
            <div id="pharmt-${prefix}-poses" hidden>
              <p id="pharmt-${prefix}-pose-label"></p>
              <label for="pharmt-${prefix}-pose">Compared pose</label>
              <select id="pharmt-${prefix}-pose"></select>
              <div class="pharmt-actions">
                <button data-action="prepare_compared_pose">Prepare compared pose view</button>
                <button data-destination="notebook">Show below the notebook cell</button>
                <button data-destination="window">Open in a window</button>
              </div>
            </div>
          </details>`;
  }

  el.innerHTML = `
    <div class="pharmt-panel" data-pharmt-page="${page}">
      <label data-pharmt-pages="models build evaluate results" ${page === "models" ? "hidden" : ""}>Model revision <select id="pharmt-model"></select></label>
      <section class="pharmt-task" data-pharmt-pages="models" aria-label="Model revisions">
        <div class="pharmt-fields">
          <label>Open native model <input id="pharmt-file" type="file" accept=".json,application/json"></label>
          <label id="pharmt-model-filter-field" hidden>Find a model <input id="pharmt-model-filter" type="search"></label>
        </div>
        <p id="pharmt-model-empty" class="pharmt-note">Open a native JSON model or add a site.</p>
        <ul id="pharmt-model-rows" class="pharmt-list" aria-label="Model revisions"></ul>
        <p id="pharmt-overlay-status" role="status"></p>
      </section>
      <details id="pharmt-attached" class="pharmt-task" data-pharmt-pages="models" open hidden>
        <summary>Attached pharmacophore</summary>
        <div class="pharmt-summary" id="pharmt-summary"></div>
        <div class="pharmt-actions">
          <button class="pharmt-primary" id="pharmt-render">Show attached model</button>
          <button id="pharmt-clear">Clear attached drawing</button>
        </div>
        <p class="pharmt-status" id="pharmt-status" role="status"></p>
      </details>
      <div id="pharmt-model-inspector" class="pharmt-inspector" data-pharmt-pages="" hidden>
        <ul id="pharmt-site-rows" class="pharmt-list" aria-label="Interaction sites"></ul>
        <p id="pharmt-site-summary" class="pharmt-note" hidden></p>
        <details>
          <summary>Site evidence and display settings</summary>
          <pre id="pharmt-sites"></pre>
          <div class="pharmt-fields">
        <label>Site body opacity <input id="pharmt-overlay-opacity" type="number" min="0" max="1" step="any"></label>
        <label title="Requires MolSysViewer support for oriented aromatic glyphs">
          <input type="checkbox" id="pharmt-fill-disks"> Fill aromatic disks
        </label>
          </div>
        <div class="pharmt-actions">
          <button data-action="show_model">Apply display settings</button>
          <button data-action="save_model">Download JSON</button>
        </div>
        </details>
        <div id="pharmt-site-centers" hidden>
          <div class="pharmt-actions">
            <button data-action="show_site_centers">Show pickable site centers</button>
            <button data-action="clear_site_centers">Clear site centers</button>
          </div>
          <pre id="pharmt-picked-site" aria-live="polite"></pre>
          <p id="pharmt-site-center-status" role="status"></p>
        </div>
      </div>
      <details class="pharmt-task" data-pharmt-pages="models" data-overlay-editor>
        <summary>Manage scene overlays</summary>
        <label>Overlay <select id="pharmt-overlay"></select></label>
        <div class="pharmt-actions">
          <button data-action="hide_overlay">Hide</button>
          <button data-action="show_overlay">Show overlay</button>
          <button data-action="remove_overlay">Remove overlay</button>
        </div>
        <label>Overlay site index <input id="pharmt-overlay-site" type="number" min="0" step="1"></label>
        <div class="pharmt-actions">
          <button data-action="hide_overlay_site">Hide site</button>
          <button data-action="show_overlay_site">Show site</button>
          <button data-action="focus_overlay_site">Focus site</button>
        </div>
      </details>
      <details class="pharmt-task" data-pharmt-pages="models">
        <summary>Open a BindingSite association</summary>
        <label>Saved BindingSite JSON <input id="pharmt-binding-site-file" type="file" accept=".json,application/json"></label>
        <label>Exact hypothesis JSON <input id="pharmt-binding-hypothesis-file" type="file" accept=".json,application/json"></label>
        <button id="pharmt-import-binding-site">Open association</button>
        <pre id="pharmt-binding-site-status" aria-live="polite"></pre>
      </details>
      <details class="pharmt-task" data-pharmt-pages="models">
        <summary>Save and reopen a project</summary>
        <p>Use paths on the Python host. When reopening, files default to the manifest folder.</p>
        <label>Project manifest path <input id="pharmt-project-path" placeholder="project.json"></label>
        <label>Native query JSON path <input id="pharmt-project-query"></label>
        <label>Saved screening result path <input id="pharmt-project-run"></label>
        <label>MolSysViewer session path (optional) <input id="pharmt-project-session" placeholder="scene.msv"></label>
        <label>Query overlay to manage after reopening <select id="pharmt-project-overlay"></select></label>
        <label><input type="checkbox" id="pharmt-project-keep-overlay"> Scene already contains the query overlay</label>
        <div class="pharmt-actions">
          <button data-action="save_project">Save project manifest</button>
          <button data-action="open_project">Reopen project</button>
        </div>
        <pre id="pharmt-project-status" aria-live="polite"></pre>
        <div id="pharmt-project-view" class="pharmt-actions" hidden>
          <button data-project-destination="notebook">Show project below the notebook cell</button>
          <button data-project-destination="window">Open project in a window</button>
        </div>
      </details>
      <details class="pharmt-task" data-pharmt-pages="models" data-site-editor>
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
        <details data-site-source><summary>Molecular selection and state</summary></details>
        <button class="pharmt-primary" data-action="add_site">Add site</button>
        <details id="pharmt-site-placement" hidden>
          <summary>Place on a work plane</summary>
          <label>Point on plane (x, y, z) <input id="pharmt-plane-point" value="0, 0, 0"></label>
          <label>Plane normal (x, y, z) <input id="pharmt-plane-normal" value="0, 0, 1"></label>
          <label>Placement canvas
            <select id="pharmt-placement-canvas">
              <option value="primary">Primary canvas</option><option value="popup">External canvas</option>
            </select>
          </label>
          <button id="pharmt-place-site" data-action="place_site">Place on canvas</button>
          <p id="pharmt-placement-status" role="status"></p>
        </details>
      </details>
      <section class="pharmt-card" data-pharmt-pages="build evaluate">
        <label>Method <select id="pharmt-source-method"></select></label>
        <p id="pharmt-source-context" class="pharmt-note" hidden>Load a molecular system in Studio to use this method.</p>
        <div id="pharmt-source-fields" class="pharmt-fields">
        <label>MolSysMT atom selection <input id="pharmt-selection" placeholder="Use active selection"></label>
        <label>Chemical state
          <select id="pharmt-state"><option value="reference">Reference</option><option value="structure">Associated with the structure</option></select>
        </label>
        <label>Explicit state index <input id="pharmt-state-index" type="number" min="0" step="1" placeholder="Optional"></label>
        </div>
        <div class="pharmt-fields" data-pharmt-pages="build" data-source-fields="review_receptor" hidden>
          <label>Donor offsets <input id="pharmt-donor-offsets" value="2.8 angstrom"></label>
          <label>Aromatic offsets <input id="pharmt-aromatic-offsets" value="3.5 angstrom"></label>
          <label>Matching radius <input id="pharmt-projection-radius" value="1.5 angstrom"></label>
          <label>Maximum hypotheses <input id="pharmt-max-models" type="number" min="0" max="50" step="1" value="4"></label>
        </div>
        <div class="pharmt-fields" data-pharmt-pages="build" data-source-fields="review_complex" hidden>
          <label>Names of stored MolSysMT analyses <input id="pharmt-interaction-names" placeholder="Separate names with commas"></label>
        </div>
        <div class="pharmt-fields" data-pharmt-pages="build" data-source-fields="review_consensus" hidden>
          <label>Prepared ligand selections, one per line <textarea id="pharmt-ligands" rows="3"></textarea></label>
          <label>Method <select id="pharmt-consensus-method">
            <option value="aligned">Aligned to the first ligand</option>
            <option value="aligned_cliques">Aligned, alternative hypotheses</option>
            <option value="rigid">Rigid consensus</option>
          </select></label>
          <label><input id="pharmt-aligned-frame" type="checkbox"> Ligand coordinates are already aligned</label>
          <label>Minimum supporting ligands <input id="pharmt-min-support" type="number" value="2" min="2" max="8" step="1"></label>
          <label>Center tolerance <input id="pharmt-consensus-tolerance" value="1.5 angstrom"></label>
        </div>
        <div class="pharmt-fields" data-pharmt-pages="evaluate" data-source-fields="review_rigid_pose" hidden>
          <label>Maximum rigid trials <input id="pharmt-pose-trials" type="number" value="1000" min="1" max="10000" step="1"></label>
          <label>Prepared structure indices <input id="pharmt-conformer-frames" placeholder="Current structure or e.g. 0, 3, 5"></label>
        </div>
        <details>
          <summary>Replay options</summary>
          <label>Save molecular snapshot <input id="pharmt-source-snapshot" placeholder="Optional new .h5msm path on Python host"></label>
        </details>
        <div class="pharmt-actions">
          <button data-action="review_build">Review ligand query</button>
          <button data-action="review_receptor">Review receptor region</button>
          <button data-action="review_complex">Review complex model</button>
          <button data-action="review_consensus">Review ligand consensus</button>
          <button data-action="review_evaluate">Review placed pose</button>
          <button data-action="review_frame_scores">Review structure scores</button>
          <button data-action="review_rigid_pose">Review rigid fitting</button>
          <button data-action="inspect_chemistry">Inspect chemistry</button>
          <button class="pharmt-primary" data-action="confirm_source" disabled>Run reviewed operation</button>
        </div>
        <p class="pharmt-report" id="pharmt-result" role="status"></p>
        <div data-pharmt-pages="evaluate" class="pharmt-stack">
        <pre id="pharmt-last-placed" aria-live="polite" hidden></pre>
        ${evidenceMarkup("placed", "Inspect placed-pose evidence", "Pose evidence")}
        <div id="pharmt-frame-evidence" hidden>
          <pre id="pharmt-frame-report" aria-live="polite"></pre>
          ${evidenceMarkup("score", "Inspect selected structure", "Structure evidence")}
          <button data-action="clear_frame_scores">Clear structure scores</button>
        </div>
        <div id="pharmt-poses" hidden>
          <p id="pharmt-pose-label"></p>
          <label>Pose <select id="pharmt-pose"></select></label>
          <div class="pharmt-actions">
            <button data-action="prepare_pose">Prepare pose view</button>
            <button data-destination="notebook">Show below the notebook cell</button>
            <button data-destination="window">Open in a window</button>
          </div>
        </div>
        </div>
        <textarea id="pharmt-recipe" rows="4" readonly aria-label="Python recipe" hidden></textarea>
        <button id="pharmt-copy-recipe" hidden>Copy Python recipe</button>
        <button id="pharmt-source-recipe" hidden>Download source recipe</button>
        <div id="pharmt-trajectory-capture"></div>
      </section>
      <details class="pharmt-task" data-pharmt-pages="models" data-model-tool>
        <summary>Compare models</summary>
        <p>Supports positive point and sphere sites.</p>
        <label for="pharmt-candidate">Candidate</label>
        <select id="pharmt-candidate"></select>
        <label>Center distance tolerance <input id="pharmt-model-tolerance" placeholder="0.15 nm"></label>
        <label><input type="checkbox" id="pharmt-shared-frame"> Both models use the same coordinate system</label>
        <button data-action="compare_models">Compare with selected model</button>
        <p id="pharmt-comparison" aria-live="polite"></p>
        <p id="pharmt-model-comparison-status" role="status"></p>
        <div id="pharmt-model-comparison-results" hidden>
          <div class="pharmt-actions">
            <button data-show-comparison-model="reference">Show reference</button>
            <button data-show-comparison-model="candidate">Show candidate</button>
          </div>
          <label for="pharmt-model-comparison-scope">Comparison sites</label>
          <select id="pharmt-model-comparison-scope">
            <option value="pairs">Matched pairs</option>
            <option value="reference">Unpaired reference sites</option>
            <option value="candidate">Unpaired candidate sites</option>
          </select>
          <div id="pharmt-model-comparison-table" class="pharmt-comparison-table"></div>
          <div class="pharmt-actions">
            <button id="pharmt-model-comparison-previous">Previous sites</button>
            <span id="pharmt-model-comparison-range" aria-live="polite"></span>
            <button id="pharmt-model-comparison-next">Next sites</button>
          </div>
        </div>
      </details>
      <details class="pharmt-task" data-pharmt-pages="models" data-model-tool>
        <summary>Curate a variant</summary>
        <label>Variant name <input id="pharmt-variant-name" placeholder="Optional"></label>
        <label>Site index <input id="pharmt-site-index" type="number" min="0" step="1" value="0"></label>
        <label>New radius (nm) <input id="pharmt-edit-radius" type="number" min="0" step="any"></label>
        <label>New weight <input id="pharmt-edit-weight" type="number" min="0" step="any"></label>
        <label>Essential <select id="pharmt-essential">
          <option value="">Keep</option><option value="true">Yes</option><option value="false">No</option>
        </select></label>
        <button data-action="edit_model">Create variant</button>
      </details>
      <details class="pharmt-task" data-pharmt-pages="screening" open>
        <summary>Prepared library screening</summary>
        <label>Prepared run <select id="pharmt-prepared"></select></label>
        <p id="pharmt-prepared-help">Attach local inputs with <code>ph.screening.attach_prepared</code> or the received PubChem3D pilot with <code>ph.screening.attach_pubchem3d_pilot</code> in Python.</p>
        <details class="pharmt-task">
          <summary>Reopen a prepared run</summary>
          <label>Run folder on Python host <input id="pharmt-prepared-folder"></label>
          <label><input id="pharmt-prepared-local" type="checkbox"> Allow the bounded local worker</label>
          <button data-action="open_prepared">Reopen run</button>
          <p id="pharmt-prepared-open-status" role="status"></p>
        </details>
        <div class="pharmt-actions">
          <button data-action="review_prepared">Review plan</button>
          <button data-action="stop_prepared" disabled>Stop after current work</button>
          <button data-action="inspect_prepared" disabled>Inspect saved progress</button>
        </div>
        <pre id="pharmt-prepared-plan"></pre>
        <div id="pharmt-prepared-launch" hidden>
          <label>Confirmations this pass <input id="pharmt-prepared-limit" type="number" min="1" max="32" step="1" placeholder="All pending work"></label>
          <button data-action="start_prepared" disabled>Start or resume screening</button>
        </div>
        <p id="pharmt-prepared-start-status" role="status"></p>
        <pre id="pharmt-prepared-progress" aria-live="polite"></pre>
        <details class="pharmt-task" id="pharmt-prepared-export" hidden>
          <summary>Export confirmed results</summary>
          <label>New result file on Python host <input id="pharmt-prepared-output" placeholder="outcomes.jsonl"></label>
          <label>Result file format <select id="pharmt-prepared-format">
            <option value="jsonl">JSONL · native reports</option>
            <option value="csv">CSV · identifiers, status and score</option>
          </select></label>
          <button data-action="export_prepared">Write results</button>
          <p id="pharmt-prepared-export-status" role="status"></p>
          <button id="pharmt-prepared-export-receipt" hidden>Download export receipt</button>
        </details>
      </details>
      <details class="pharmt-task" data-pharmt-pages="results" open>
        <summary>Saved screening runs</summary>
        <label>Run <select id="pharmt-run"></select></label>
        <button data-action="inspect_saved">View saved progress</button>
        <p id="pharmt-run-help">Inspect saved progress for a prepared run, reopen a project, or attach a native result with <code>ph.screening.inspect_saved</code> in Python.</p>
        <pre id="pharmt-progress" aria-live="polite"></pre>
        <details class="pharmt-task">
          <summary>Browse saved work items</summary>
          <label for="pharmt-work-criterion">Ranking criterion</label>
          <select id="pharmt-work-criterion">
            <option value="">Choose a criterion</option>
            <option value="checked_pose_coverage@1">Checked pose coverage</option>
            <option value="seeded_hit@1">Seeded hit</option>
          </select>
          <button data-action="rank_saved_work" disabled>Rank observed scores</button>
          <div id="pharmt-rank-plot" hidden>
            <label for="pharmt-rank-plot-pose">Pose opened from the chart</label>
            <select id="pharmt-rank-plot-pose">
              <option value="original">Original</option><option value="fitted">Fitted</option>
            </select>
            <button data-action="plot_saved_work" disabled>Open floating score chart</button>
            <p id="pharmt-rank-plot-status" role="status"></p>
          </div>
          <label>Work status <select id="pharmt-work-filter">
            <option value="">All work</option><option value="matched">Matched</option>
            <option value="not_matched">Not matched</option><option value="failed">Failed</option>
            <option value="pending">Pending</option>
          </select></label>
          <label>Exact source key <input id="pharmt-work-source" placeholder="All sources"></label>
          <div class="pharmt-actions">
            <button data-action="page_saved_work">Browse work</button>
            <button data-action="page_saved_work" data-page-step="-1" disabled>Previous page</button>
            <button data-action="page_saved_work" data-page-step="1" disabled>Next page</button>
          </div>
          <p id="pharmt-work-page" aria-live="polite"></p>
          <details id="pharmt-ranking-chart" hidden>
            <summary>Inspect scores in a chart</summary>
            <ol id="pharmt-ranking-bars" class="pharmt-ranking-bars" aria-label="Ranked saved scores"></ol>
          </details>
          <label for="pharmt-work-item">Work item</label>
          <select id="pharmt-work-item"></select>
          <button data-action="inspect_saved_work" disabled>Inspect work item</button>
          <button id="pharmt-work-recipe" hidden>Download work recipe</button>
          <pre id="pharmt-work-detail" aria-live="polite"></pre>
          <p id="pharmt-saved-pose-status" role="status"></p>
          <div id="pharmt-saved-poses" hidden>
            <p id="pharmt-saved-pose-label"></p>
            <label for="pharmt-saved-pose">Saved pose</label>
            <select id="pharmt-saved-pose"></select>
            <div class="pharmt-actions">
              <button data-action="prepare_saved_pose">Prepare saved pose view</button>
              <button data-destination="notebook">Show below the notebook cell</button>
              <button data-destination="window">Open in a window</button>
            </div>
          </div>
        </details>
        <details class="pharmt-task">
          <summary>Compare two saved runs</summary>
          <label for="pharmt-baseline-run">Baseline run</label>
          <select id="pharmt-baseline-run"></select>
          <label for="pharmt-comparison-run">Comparison run</label>
          <select id="pharmt-comparison-run"></select>
          <label for="pharmt-run-criterion">Score criterion</label>
          <select id="pharmt-run-criterion">
            <option value="">Choose a criterion</option>
            <option value="checked_pose_coverage">Checked pose coverage</option>
            <option value="seeded_hit">Seeded hit</option>
          </select>
          <label for="pharmt-cohort-file">Cohort and work mappings (JSON)</label>
          <input type="file" id="pharmt-cohort-file" accept=".json,application/json">
          <button data-action="compare_saved" disabled>Compare saved runs</button>
          <button id="pharmt-comparison-recipe" hidden>Download comparison recipe</button>
          <div id="pharmt-run-comparison" aria-live="polite"></div>
          ${comparedSamplesMarkup("compared")}
        </details>
      </details>
      <details class="pharmt-task" data-pharmt-pages="results">
        <summary>Replay a recipe</summary>
        <label for="pharmt-replay-file">Recipe JSON</label>
        <input type="file" id="pharmt-replay-file" accept=".json,application/json">
        <label for="pharmt-replay-base">Asset folder on Python host</label>
        <input id="pharmt-replay-base" placeholder="Current folder">
        <details class="pharmt-task" id="pharmt-replay-paths" hidden>
          <summary>Relocated files</summary>
          <label data-replay-role="run" hidden>Run file <input placeholder="Optional path on Python host"></label>
          <label data-replay-role="baseline" hidden>Baseline file <input placeholder="Optional path on Python host"></label>
          <label data-replay-role="comparison" hidden>Comparison file <input placeholder="Optional path on Python host"></label>
          <label data-replay-role="prepared" hidden>Prepared run folder <input placeholder="Optional path on Python host"></label>
          <label data-replay-role="source" hidden>Molecular snapshot file <input placeholder="Optional path on Python host"></label>
        </details>
        <p id="pharmt-replay-description"></p>
        <button data-action="replay_recipe" disabled>Replay recipe</button>
        <pre id="pharmt-replay-report" aria-live="polite"></pre>
        <div id="pharmt-replayed-ranking-chart" hidden>
          <div id="pharmt-replayed-rank-plot" hidden>
            <label for="pharmt-replayed-rank-plot-pose">Pose opened from the replayed chart</label>
            <select id="pharmt-replayed-rank-plot-pose">
              <option value="original">Original</option><option value="fitted">Fitted</option>
            </select>
            <button data-action="plot_replayed_ranking">Open replayed floating score chart</button>
            <p id="pharmt-replayed-rank-plot-status" role="status"></p>
          </div>
          <ol id="pharmt-replayed-ranking-bars" class="pharmt-ranking-bars" aria-label="Replayed ranked scores"></ol>
          <button id="pharmt-replayed-work-recipe" hidden>Download selected work recipe</button>
          <pre id="pharmt-replayed-ranking-detail" aria-live="polite"></pre>
        </div>
        <div id="pharmt-replay-comparison" class="pharmt-comparison-table"></div>
        ${comparedSamplesMarkup("replayed-compared")}
        <div id="pharmt-replay-models" hidden>
          <label for="pharmt-replay-model">Replayed model</label>
          <select id="pharmt-replay-model"></select>
          <button data-action="show_replayed_model">Add and show replayed model</button>
        </div>
        <div id="pharmt-replay-poses" hidden>
          <p id="pharmt-replay-pose-label"></p>
          <label for="pharmt-replay-pose">Replayed pose</label>
          <select id="pharmt-replay-pose"></select>
          <div class="pharmt-actions">
            <button data-action="prepare_replayed_pose">Prepare replayed pose view</button>
            <button data-destination="notebook">Show below the notebook cell</button>
            <button data-destination="window">Open in a window</button>
          </div>
        </div>
        <p id="pharmt-replay-status" role="status"></p>
        <div id="pharmt-trajectory-replay"></div>
      </details>
      <div id="pharmt-trajectory-view" data-pharmt-pages="build evaluate results" hidden>
        <button data-action="prepare_trajectory_view">Prepare a view of scored structures</button>
        <button data-trajectory-destination="notebook">Show scored structures below the notebook cell</button>
        <button data-trajectory-destination="window">Open scored structures in a window</button>
        <p id="pharmt-trajectory-status" role="status"></p>
      </div>
      <details class="pharmt-task" data-pharmt-pages="results">
        <summary>Validate prepared ligands</summary>
        <label for="pharmt-validation-kind">Validation method</label>
        <select id="pharmt-validation-kind">
          <option value="retrospective">Retrospective</option>
          <option value="loo">Leave one out</option>
        </select>
        <p>Use distinct complete ligands in the displayed structure and reference chemical state.</p>
        <label for="pharmt-validation-actives">Active ligand selections, one per line</label>
        <textarea id="pharmt-validation-actives" rows="3"></textarea>
        <div id="pharmt-validation-decoys-group">
          <label for="pharmt-validation-decoys">Decoy ligand selections, one per line</label>
          <textarea id="pharmt-validation-decoys" rows="3"></textarea>
        </div>
        <div id="pharmt-validation-loo-options" hidden>
          <label><input type="checkbox" id="pharmt-validation-aligned"> Ligand coordinates are already aligned</label>
          <label>Minimum consensus sites <input type="number" id="pharmt-validation-sites" value="1" min="1" max="8" step="1"></label>
        </div>
        <div class="pharmt-actions">
          <button data-action="review_validation">Review validation</button>
          <button data-action="run_validation" disabled>Run reviewed validation</button>
        </div>
        <pre id="pharmt-validation-plan" role="status"></pre>
        <div class="pharmt-actions">
          <button id="pharmt-export-validation-evidence" disabled>Download validation evidence</button>
          <label for="pharmt-validation-file">Open validation evidence</label>
          <input id="pharmt-validation-file" type="file" accept=".json,application/json">
        </div>
        <p id="pharmt-validation-file-status" role="status"></p>
        <pre id="pharmt-validation-report" aria-live="polite"></pre>
        <div id="pharmt-retrospective-evidence" hidden>
          <label for="pharmt-validation-threshold">Score threshold</label>
          <input type="number" id="pharmt-validation-threshold" min="0" max="1" step="any" value="0.5" aria-describedby="pharmt-threshold-summary">
          <p id="pharmt-threshold-summary" aria-live="polite"></p>
          <div id="pharmt-retrospective-plot-controls" hidden>
            <button id="pharmt-retrospective-plot">Plot scores at or above threshold</button>
            <p id="pharmt-retrospective-plot-status" role="status"></p>
          </div>
          <div id="pharmt-threshold-table" class="pharmt-evidence-table"></div>
          <p id="pharmt-retrospective-status" role="status"></p>
        </div>
        <div id="pharmt-loo-rounds" hidden>
          <div id="pharmt-loo-plot-controls" hidden>
            <button id="pharmt-loo-plot">Open floating round fits</button>
            <p id="pharmt-loo-plot-note"></p>
            <p id="pharmt-loo-plot-status" role="status"></p>
          </div>
          <label for="pharmt-loo-round">Held-out ligand</label>
          <select id="pharmt-loo-round"></select>
          <pre id="pharmt-loo-detail" aria-live="polite"></pre>
          <button id="pharmt-loo-select" hidden>Select held-out atoms</button>
          ${evidenceMarkup("loo", "Inspect round pose evidence", "Round evidence group", false)}
          <div id="pharmt-loo-poses" hidden>
            <p id="pharmt-loo-pose-label"></p>
            <label for="pharmt-loo-pose">Held-out pose</label>
            <select id="pharmt-loo-pose"></select>
            <div class="pharmt-actions">
              <button data-action="prepare_loo_pose">Prepare round pose view</button>
              <button data-destination="notebook">Show below the notebook cell</button>
              <button data-destination="window">Open in a window</button>
            </div>
          </div>
          <p id="pharmt-loo-view-status" role="status"></p>
        </div>
      </details>
      <p id="pharmt-work-status" role="status"></p>
    </div>
  `;

  const panel = el.firstElementChild;
  const inactive = document.createDocumentFragment();
  const query = selector => panel.querySelector(selector) ?? inactive.querySelector(selector);
  const queryAll = selector => [...panel.querySelectorAll(selector), ...inactive.querySelectorAll(selector)];
  if (page === "models") {
    query("[data-site-source]").append(query("#pharmt-source-fields"));
    query("[data-overlay-editor]").before(query("[data-site-editor]"));
    query("#pharmt-model-inspector").append(...queryAll("[data-model-tool]"));
  }
  for (const section of panel.querySelectorAll("[data-pharmt-pages]")) {
    if (panel.contains(section) && !section.dataset.pharmtPages.split(" ").includes(page)) {
      inactive.append(section);
    }
  }

  const summaryEl = query("#pharmt-summary");
  const renderBtn = query("#pharmt-render");
  const clearBtn = query("#pharmt-clear");
  const statusEl = query("#pharmt-status");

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
    query("#pharmt-attached").hidden = !state.has_pharmacophore;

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
    renderBtn.textContent = state.status === "rendering" ? "Showing…" : "Show attached model";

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

  const find = (id) => query("#pharmt-" + id);
  const value = (id) => find(id).value;
  const optional = (id) => value(id) === "" ? null : Number(value(id));
  const confirm = query('[data-action="confirm_source"]');
  let reviewToken = null;
  let reviewRequest = 0;
  let mounted = true;
  let projectView = null;
  let preparedReview = null;
  let preparedState = null;
  let comparisonRequest = 0;
  let modelComparisonRequest = 0;
  let modelComparison = null;
  let savedRuns = [];
  let workRequest = 0;
  let workPage = null;
  let cohortText = null;
  let comparing = false;
  let replayRequest = 0;
  let replayToken = null;
  let replayRankRequest = 0;
  let replayRankedWorkKey = null;
  let replayText = null;
  let trajectoryView = null;
  let validationRequest = 0;
  let validationToken = null;
  let validationFileRequest = 0;
  const runValidation = query('[data-action="run_validation"]');
  const actions = new AbortController();
  const listen = { signal: actions.signal };
  const sourceFields = () => ({
    selection: value("selection").trim() || null,
    chemical_state: optional("state-index") ?? value("state"),
  });

  const ownerDocument = el.ownerDocument;
  const draftStores = ownerDocument[Symbol.for("pharmacophoremt.panel-drafts")] ??= new Map();
  const draftFields = 'input[id]:not([type="file"], #pharmt-prepared-limit), textarea[id]:not([readonly]), select[id]';
  let workspaceDraft = null;
  let pageDraft = null;
  function restoreDraft(scope) {
    if (workspaceDraft || !scope) return false;
    workspaceDraft = draftStores.get(scope) ?? {model: "", pages: {}};
    draftStores.set(scope, workspaceDraft);
    pageDraft = workspaceDraft.pages[page] ??= {fields: {}, open: {}};
    modelExpanded = pageDraft.modelExpanded !== false;
    for (const field of queryAll(draftFields)) {
      const previous = pageDraft.fields[field.id];
      if (previous === undefined) continue;
      if (field.type === "checkbox") field.checked = previous;
      else if (field.tagName !== "SELECT" || Array.from(field.options).some(option => option.value === previous)) {
        field.value = previous;
      }
    }
    for (const details of queryAll("details")) {
      const name = details.id || details.querySelector(":scope > summary")?.textContent.trim();
      if (name && name in pageDraft.open) details.open = pageDraft.open[name];
    }
    showGeometry();
    updateConsensusControls();
    resetValidationReview();
    applySourceMethod();
    return true;
  }
  function saveDraft() {
    if (!pageDraft) return;
    pageDraft.modelExpanded = modelExpanded;
    for (const field of panel.querySelectorAll(draftFields)) {
      pageDraft.fields[field.id] = field.type === "checkbox" ? field.checked : field.value;
    }
    for (const details of panel.querySelectorAll("details")) {
      const name = details.id || details.querySelector(":scope > summary")?.textContent.trim();
      if (name) pageDraft.open[name] = details.open;
    }
  }

  function fill(selector, rows, chosen, placeholder = "Choose " + selector) {
    const select = find(selector);
    const current = chosen ?? (select.value || pageDraft?.fields[select.id]);
    select.replaceChildren(new Option(placeholder, ""));
    for (const row of rows) select.add(new Option(row.label, row.id));
    if (rows.some(row => row.id === current)) select.value = current;
  }

  let modelRows = [];
  let modelOverlays = [];
  let inspectedModel = null;
  let modelExpanded = true;

  function rowButton(text, handler, key) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = text;
    button.dataset.focusKey = key;
    button.addEventListener("click", () => {
      if (mounted && panel.contains(button)) handler();
    });
    return button;
  }

  function renderModels() {
    const list = find("model-rows");
    const inspector = find("model-inspector");
    const filter = find("model-filter");
    const selected = value("model");
    const focus = list.contains(ownerDocument.activeElement) ? ownerDocument.activeElement.dataset.focusKey : null;
    inactive.append(inspector);
    inspector.hidden = true;
    find("model-filter-field").hidden = modelRows.length < 2 && !filter.value;
    const expression = filter.value.trim().toLowerCase();
    const matches = modelRows.filter(row => row.label.toLowerCase().includes(expression));
    const empty = find("model-empty");
    empty.hidden = matches.length > 0;
    empty.textContent = modelRows.length ? "No models match the search." : "Open a native JSON model or add a site.";
    list.replaceChildren(...matches.map(row => {
      const item = document.createElement("li");
      const line = document.createElement("div");
      line.className = "pharmt-list-row";
      const expanded = row.id === selected && modelExpanded;
      const choose = rowButton(row.label, () => {
        saveDraft();
        modelExpanded = row.id !== value("model") || !modelExpanded;
        find("model").value = row.id;
        find("model").dispatchEvent(new Event("input", {bubbles: true}));
        if (workspaceDraft) workspaceDraft.model = row.id;
        updateModelInspector();
        renderModels();
      }, `model:${row.id}`);
      choose.className = "pharmt-row-title";
      choose.dataset.modelId = row.id;
      choose.setAttribute("aria-expanded", String(expanded));
      if (expanded) choose.setAttribute("aria-controls", inspector.id);
      const overlay = modelOverlays.find(item => item.id === row.id);
      line.append(choose, rowButton("Show", () => {
        send("show_registered_model", {model_id: row.id});
      }, `show:${row.id}`));
      if (overlay) line.append(rowButton("Hide", () => send("hide_overlay", {overlay_id: overlay.id}), `hide:${row.id}`));
      item.classList.toggle("pharmt-selected", expanded);
      item.append(line);
      if (expanded) {
        inspector.hidden = false;
        item.append(inspector);
      }
      return item;
    }));
    if (focus) [...list.querySelectorAll("[data-focus-key]")]
      .find(button => button.dataset.focusKey === focus)?.focus({preventScroll: true});
  }

  function renderSiteRows(rows) {
    const modelId = value("model");
    const overlay = modelOverlays.find(row => row.id === modelId);
    const list = find("site-rows");
    const focus = list.contains(ownerDocument.activeElement) ? ownerDocument.activeElement.dataset.focusKey : null;
    list.replaceChildren(...rows.map(row => {
      const item = document.createElement("li");
      const line = document.createElement("div");
      line.className = "pharmt-list-row";
      const name = document.createElement("span");
      name.className = "pharmt-row-title";
      name.textContent = `${row.index} · ${row.features.join(", ")} · ${row.shape}`;
      line.append(name);
      if (overlay?.site_indices.includes(row.index)) {
        for (const [label, action] of [["Show", "show_overlay_site"], ["Hide", "hide_overlay_site"], ["Focus", "focus_overlay_site"]]) {
          const button = rowButton(label, () => send(action, {overlay_id: modelId, site_index: row.index}), `site:${row.index}:${action}`);
          button.setAttribute("aria-label", `${label} site ${row.index}`);
          line.append(button);
        }
      }
      item.append(line);
      return item;
    }));
    if (focus) [...list.querySelectorAll("[data-focus-key]")]
      .find(button => button.dataset.focusKey === focus)?.focus({preventScroll: true});
  }

  function updateModelInspector() {
    const selected = value("model");
    if (!modelExpanded || selected === inspectedModel) return;
    inspectedModel = selected;
    inspectedSites = [];
    find("sites").textContent = "";
    find("site-summary").hidden = true;
    renderSiteRows([]);
    if (selected) send("inspect_model", {model_id: selected});
  }

  let inspectedSites = [];
  function updateModels(msg) {
    modelRows = msg.models;
    modelOverlays = msg.overlays;
    if (msg.selected) modelExpanded = true;
    updateModelInspector();
    if (msg.inspected_model === value("model")) {
      inspectedSites = msg.site_rows;
      const summary = find("site-summary");
      summary.hidden = msg.site_count === inspectedSites.length && msg.site_count > 0;
      summary.textContent = msg.site_count ? `Showing ${inspectedSites.length} of ${msg.site_count} sites. Use Python for the full model.` : "No interaction sites.";
    }
    renderSiteRows(inspectedSites);
    renderModels();
  }

  function onState(msg) {
    if (msg?.type === "state") applyState(msg.state);
    if (msg?.type === "phmt-frame-score") {
      showFrameScore(msg.frame_score);
      scoreInspector.update(msg);
      return;
    }
    if (msg?.type === "presentation_closed") {
      if (projectView?.id === msg.id) showProjectView(null);
      fitPoses.closed(msg.id);
      savedPoses.closed(msg.id);
      attachedComparison.closed(msg.id);
      replayedComparison.closed(msg.id);
      replayPoses.closed(msg.id);
      looRounds.closed(msg.id);
      if (trajectoryView?.handle === msg.id) showTrajectory({...trajectoryView, handle: null});
    }
    if (msg?.type !== "phmt-workspace") return;
    hasMolecularSource = msg.has_molecular_source ?? true;
    find("source-context").hidden = hasMolecularSource;
    const restored = restoreDraft(msg.panel_scope);
    applySourceMethod();
    placedInspector.update(msg);
    scoreInspector.update(msg);
    if (msg.model_comparison_request === modelComparisonRequest ||
        (modelComparisonRequest === 0 && msg.model_comparison_page)) {
      if (msg.model_comparison_page) renderModelComparison(msg.model_comparison_page);
      if (msg.model_comparison_status !== undefined) {
        find("model-comparison-status").textContent = msg.model_comparison_status;
      }
    }
    if (msg.frame_score !== undefined) showFrameScore(msg.frame_score);
    find("site-placement").hidden = !msg.site_placement_available;
    if (msg.placement_status !== undefined) find("placement-status").textContent = msg.placement_status;
    const selected = (restored && workspaceDraft.model) || msg.selected || value("model")
      || workspaceDraft?.model || msg.models[0]?.id;
    fill("model", msg.models, selected);
    if (workspaceDraft) workspaceDraft.model = value("model");
    find("site-centers").hidden = !msg.site_picking_available;
    query('[data-action="show_site_centers"]').disabled = !msg.models.length;
    query('[data-action="clear_site_centers"]').disabled = !msg.site_centers_active;
    const picked = msg.picked_site;
    find("picked-site").textContent = picked
      ? `${picked.model_name || "Untitled"} · Site ${picked.site_index}\n${picked.features.join(", ")} · ${picked.shape} · ${picked.essential ? "essential" : "optional"} · weight ${picked.weight}`
      : "";
    find("site-center-status").textContent = msg.site_center_status ?? (
      msg.site_centers_active && !picked ? "Click a site center to inspect it." : ""
    );
    fill("candidate", msg.models);
    fill("overlay", msg.overlays, msg.overlay);
    if (page === "models") updateModels(msg);
    const modelIds = new Set(msg.models.map(row => row.id));
    fill("project-overlay", msg.overlays.filter(row => modelIds.has(row.id)), undefined, "Choose an overlay (optional)");
    const priorRun = value("run");
    const priorCriterion = declaredRankingCriterion(priorRun);
    savedRuns = msg.runs;
    fill("run", savedRuns, msg.selected_run);
    const selectedRun = value("run");
    find("run-help").hidden = msg.runs.length > 0;
    find("rank-plot").hidden = !msg.result_plots_available;
    if (priorRun !== selectedRun || priorCriterion !== declaredRankingCriterion(selectedRun)) {
      selectSavedRun();
    }
    if (msg.saved_work_request === workRequest) {
      if (msg.saved_work_page) renderSavedWork(msg.saved_work_page);
      if (msg.saved_work_ranking) renderSavedWork(msg.saved_work_ranking, true);
      if (msg.saved_work_detail !== undefined) find("work-detail").textContent = msg.saved_work_detail;
      if (msg.saved_pose_views !== undefined) savedPoses.show(msg.saved_pose_views);
      if (msg.saved_pose_error !== undefined) find("saved-pose-status").textContent = msg.saved_pose_error;
      if (msg.rank_plot_status !== undefined) find("rank-plot-status").textContent = msg.rank_plot_status;
      if (msg.saved_work_recipe) workRecipe(msg.saved_work_recipe);
    }
    fill("baseline-run", msg.runs, undefined, "Choose the baseline run");
    fill("comparison-run", msg.runs, undefined, "Choose the comparison run");
    if (msg.saved_comparison_request === comparisonRequest) {
      comparing = false;
      if (msg.saved_comparison_error) {
        find("run-comparison").textContent = msg.saved_comparison_error;
      } else {
        renderRunComparison(msg.saved_comparison);
        comparisonRecipe(msg.saved_comparison_recipe);
        attachedComparison.show(msg.saved_comparison_samples);
      }
    }
    attachedComparison.update(msg);
    replayedComparison.update(msg);
    updateRunComparison();
    if (msg.replay_request === replayRequest) {
      if (msg.replay_result !== undefined) showReplay(msg.replay_result);
      if (msg.replay_rank_request === undefined ||
          (msg.replay_token === replayToken && msg.replay_rank_request === replayRankRequest)) {
        if (msg.replay_rank_detail !== undefined) find("replayed-ranking-detail").textContent = msg.replay_rank_detail;
        if (msg.replay_rank_plot_status !== undefined) find("replayed-rank-plot-status").textContent = msg.replay_rank_plot_status;
        if (msg.replay_rank_recipe) replayedWorkRecipe(msg.replay_rank_recipe);
        if (msg.replay_pose_views !== undefined) replayPoses.show(msg.replay_pose_views);
        if (msg.replay_status !== undefined) find("replay-status").textContent = msg.replay_status;
      }
    }
    if (msg.trajectory_token && msg.trajectory_token === trajectoryView?.token) {
      if (msg.trajectory_view) showTrajectory(msg.trajectory_view);
      if (msg.trajectory_error) find("trajectory-status").textContent = msg.trajectory_error;
    }
    if (msg.validation_report !== undefined) {
      find("validation-report").textContent = msg.retrospective_evidence?.summary ?? msg.loo_evidence?.summary ?? msg.validation_report;
      find("export-validation-evidence").disabled = false;
      showRetrospective(msg.retrospective_evidence, msg.result_plots_available);
      looRounds.show(msg.loo_evidence, msg.result_plots_available);
    }
    if (msg.validation_file_request === validationFileRequest) {
      find("validation-file-status").textContent = msg.validation_file_status ?? "";
      if (msg.validation_evidence_json) downloadJson(msg.validation_evidence_json, "pharmacophoremt-validation.json");
    }
    looRounds.update(msg);
    if (msg.retrospective_token === retrospective?.token) {
      if (msg.retrospective_status !== undefined) find("retrospective-status").textContent = msg.retrospective_status;
      if (msg.retrospective_plot_request === retrospectivePlotRequest && msg.retrospective_plot_status !== undefined)
        find("retrospective-plot-status").textContent = msg.retrospective_plot_status;
    }
    if (msg.project_status !== undefined) find("project-status").textContent = msg.project_status;
    if (msg.project_view !== undefined) showProjectView(msg.project_view);
    if (msg.validation_request === validationRequest) {
      validationToken = msg.validation_review ?? null;
      runValidation.disabled = !validationToken;
      find("validation-plan").textContent = msg.validation_plan;
    }
    const previousPrepared = value("prepared");
    const onlyPrepared = msg.prepared_runs.length === 1 ? msg.prepared_runs[0].id : undefined;
    fill("prepared", msg.prepared_runs, msg.selected_prepared ?? onlyPrepared);
    const selectedPrepared = value("prepared");
    if (previousPrepared !== selectedPrepared || msg.selected_prepared !== undefined) {
      resetPrepared();
    }
    find("prepared-help").hidden = msg.prepared_runs.length > 0;
    if (msg.prepared_open_status !== undefined) find("prepared-open-status").textContent = msg.prepared_open_status;
    if (msg.prepared_start_id === selectedPrepared) {
      find("prepared-start-status").textContent = msg.prepared_start_status;
    }
    if (msg.prepared_export_id === selectedPrepared) {
      find("prepared-export-status").textContent = msg.prepared_export_status;
      preparedExportReceipt(msg.prepared_export ?? null);
    }
    if (msg.prepared_state?.run_id === selectedPrepared) {
      preparedState = msg.prepared_state;
      if (msg.prepared_plan !== undefined) {
        preparedReview = msg.prepared_review ?? null;
        find("prepared-plan").textContent = msg.prepared_plan;
      }
      find("prepared-progress").textContent = msg.prepared_text;
    } else if (page === "screening" && preparedSection.open && selectedPrepared && previousPrepared !== selectedPrepared) {
      send("prepared_status", {prepared_id: selectedPrepared});
    }
    updatePreparedControls();
    if (msg.pose_views) fitPoses.show(msg.pose_views);
    if (msg.review_request != null && msg.review_request !== reviewRequest) return;
    if (msg.message !== undefined) find("work-status").textContent = msg.message;
    if (msg.binding_site_status !== undefined) find("binding-site-status").textContent = msg.binding_site_status;
    if (msg.overlay_status !== undefined) find("overlay-status").textContent = msg.overlay_status;
    if (msg.result !== undefined) find("result").textContent = msg.result;
    if (msg.last_placed !== undefined) {
      find("last-placed").textContent = msg.last_placed ?? "";
      find("last-placed").hidden = !msg.last_placed;
    }
    if (msg.sites !== undefined && (!msg.inspected_model || msg.inspected_model === value("model"))) {
      find("sites").textContent = msg.sites;
    }
    if (msg.progress !== undefined) find("progress").textContent = msg.progress;
    if (msg.recipe !== undefined) {
      find("recipe").value = msg.recipe;
      find("recipe").hidden = !msg.recipe;
      find("copy-recipe").hidden = !msg.recipe;
    }
    if (msg.source_recipe !== undefined) sourceRecipe(msg.source_recipe);
    if (msg.review_request === reviewRequest && msg.trajectory_view) showTrajectory(msg.trajectory_view);
    if (msg.review !== undefined && (msg.review_request === undefined || msg.review_request === reviewRequest)) {
      reviewToken = msg.review;
      confirm.disabled = !reviewToken;
      applySourceMethod();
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

  function showFrameScore(report) {
    find("frame-evidence").hidden = report === null;
    find("frame-report").textContent = report ?? "";
  }

  function showProjectView(view) {
    projectView = view;
    find("project-view").hidden = !view;
    for (const button of queryAll("[data-project-destination]")) {
      button.hidden = !view?.destinations.includes(button.dataset.projectDestination);
    }
  }

  for (const button of queryAll("[data-project-destination]")) {
    button.addEventListener("click", async () => {
      if (!projectView) return;
      button.disabled = true;
      try {
        const notice = await model.present_view(projectView.id, button.dataset.projectDestination);
        if (mounted && notice) find("project-status").textContent = notice;
      } catch (error) {
        if (mounted) find("project-status").textContent = String(error);
      } finally {
        if (mounted) button.disabled = false;
      }
    }, listen);
  }

  function updatePreparedControls() {
    const selected = value("prepared");
    const current = preparedState?.run_id === selected ? preparedState : null;
    query('[data-action="review_prepared"]').disabled = !selected;
    query('[data-action="stop_prepared"]').disabled =
      !current?.active || current.phase === "stopping";
    query('[data-action="inspect_prepared"]').disabled =
      !current?.saved || current.active;
    find("prepared-export").hidden = !current?.saved || current.active;
    find("prepared-launch").hidden = !preparedReview;
    query('[data-action="start_prepared"]').disabled =
      !preparedReview || !selected || current?.active || current?.phase === "complete";
  }

  function updateRunComparison() {
    const baseline = value("baseline-run");
    const comparison = value("comparison-run");
    query('[data-action="compare_saved"]').disabled =
      comparing || !cohortText || !baseline || !comparison || baseline === comparison || !value("run-criterion");
  }

  function resetRunComparison() {
    comparisonRequest += 1;
    comparing = false;
    comparisonRecipe(null);
    find("run-comparison").replaceChildren();
    attachedComparison.show(null);
    updateRunComparison();
  }

  function updateRankControls() {
    const disabled = !value("run") || !value("work-criterion");
    query('[data-action="rank_saved_work"]').disabled = disabled;
    query('[data-action="plot_saved_work"]').disabled = disabled;
  }

  function bindRankingChart(prefix, onSelect) {
    const chart = find(`${prefix}-chart`);
    const bars = find(`${prefix}-bars`);
    let current = null;

    function show(ranking) {
      current = ranking;
      bars.replaceChildren();
      chart.hidden = !ranking?.records.length;
      if (chart.hidden) return;
      for (const [index, row] of ranking.records.entries()) {
        const item = document.createElement("li");
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.workKey = row.work_key;
        const name = document.createElement("span");
        name.textContent = `${index + 1}. ${row.work_key}`;
        const bar = document.createElement("meter");
        bar.value = row.ranking_score;
        bar.setAttribute("aria-hidden", "true");
        const score = document.createElement("span");
        score.textContent = String(row.ranking_score);
        button.setAttribute(
          "aria-label",
          `Rank ${index + 1}, score ${row.ranking_score}, work item ${row.work_key}, occurrence ${row.occurrence_key}`,
        );
        button.append(name, bar, score);
        item.append(button);
        bars.append(item);
      }
    }
    function mark(workKey) {
      for (const button of bars.querySelectorAll("button")) {
        if (button.dataset.workKey === workKey) button.setAttribute("aria-current", "true");
        else button.removeAttribute("aria-current");
      }
    }
    bars.addEventListener("click", event => {
      const button = event.target.closest("button[data-work-key]");
      if (!button || !current) return;
      const workKey = button.dataset.workKey;
      mark(workKey);
      onSelect(workKey, current);
    }, listen);
    return { show, mark };
  }

  function beginSavedWork(preparing = false) {
    find("saved-pose-status").textContent = "";
    if (!preparing) {
      workRecipe(null);
      savedPoses.show(null);
      find("work-detail").textContent = "Reading saved work…";
    }
    return ++workRequest;
  }

  const attachedRanking = bindRankingChart("ranking", (workKey, ranking) => {
    find("work-item").value = workKey;
    send("inspect_ranked_work", {
      run_id: value("run"),
      work_key: workKey,
      ranking_token: ranking.token,
      saved_work_request: beginSavedWork(),
    });
  });

  function renderSavedWork(page, ranked = false) {
    workPage = ranked ? null : page;
    const rows = page?.records ?? [];
    let label = "";
    if (page && rows.length === 0) label = "No work items match.";
    if (rows.length === 1) label = `Work item ${page.offset + 1}`;
    if (rows.length > 1) label = `Work items ${page.offset + 1}–${page.offset + rows.length}`;
    if (ranked) {
      const counts = page.summary.counts;
      label = `Showing ${rows.length} of ${counts.scored_work} scored · ${page.summary.score_method} · ${counts.failed_work} failed · ${counts.pending_work} pending`;
    }
    attachedRanking.show(ranked ? page : null);
    find("work-page").textContent = label;
    fill("work-item", rows.map((row, index) => ({
      id: row.work_key,
      label: (ranked ? `${index + 1}. Score ${row.ranking_score} · ` : "") +
        `${row.work_key} · ${row.source_key} · ${row.occurrence_key}`,
    })), rows[0]?.work_key, "Choose a work item");
    query('[data-page-step="-1"]').disabled = !workPage?.offset;
    query('[data-page-step="1"]').disabled = workPage?.next_offset == null;
    query('[data-action="inspect_saved_work"]').disabled = !rows.length;
  }

  function resetSavedWork() {
    ++workRequest;
    workRecipe(null);
    renderSavedWork(null);
    find("work-detail").textContent = "";
    find("saved-pose-status").textContent = "";
    find("rank-plot-status").textContent = "";
    savedPoses.show(null);
    updateRankControls();
  }

  function declaredRankingCriterion(runId) {
    return savedRuns.find(run => run.id === runId)?.score_method ?? "";
  }

  function selectSavedRun() {
    const criterion = find("work-criterion");
    const declared = declaredRankingCriterion(value("run"));
    criterion.value = Array.from(criterion.options).some(option => option.value === declared)
      ? declared : "";
    resetSavedWork();
  }

  find("run").addEventListener("change", selectSavedRun, listen);
  for (const id of ["work-filter", "work-source", "work-criterion"]) {
    find(id).addEventListener("input", resetSavedWork, listen);
  }
  find("work-item").addEventListener("input", () => {
    ++workRequest;
    attachedRanking.mark(value("work-item"));
    workRecipe(null);
    savedPoses.show(null);
    find("work-detail").textContent = "";
    find("saved-pose-status").textContent = "";
  }, listen);

  function renderRunComparison(result, target = find("run-comparison")) {
    const makeTable = (caption, columns, rows) => {
      const table = document.createElement("table");
      table.createCaption().textContent = caption;
      const head = table.createTHead().insertRow();
      for (const title of columns) {
        const cell = document.createElement("th");
        cell.scope = "col";
        cell.textContent = title;
        head.append(cell);
      }
      const body = table.createTBody();
      for (const [label, ...values] of rows) {
        const row = body.insertRow();
        const name = document.createElement("th");
        name.scope = "row";
        name.textContent = label;
        row.append(name);
        for (const value of values) row.insertCell().textContent = value ?? "Undefined";
      }
      return table;
    };
    const description = document.createElement("p");
    description.textContent = `${result.criterion} · ${result.paired} scored in both runs (${result.actives} active, ${result.inactives} inactive)`;
    target.replaceChildren(
      description,
      makeTable("Cohort coverage", ["Status", "Baseline", "Comparison"], result.coverage),
      makeTable("Paired metrics", ["Metric", "Baseline", "Comparison", "Comparison − baseline"], result.metrics),
    );
  }

  function evidenceTable(columns) {
    const table = document.createElement("table");
    const head = table.createTHead().insertRow();
    for (const title of columns) {
      const heading = document.createElement("th");
      heading.scope = "col";
      heading.textContent = title;
      head.append(heading);
    }
    return table;
  }

  let retrospective = null;
  let retrospectivePlotRequest = 0;

  function showRetrospective(receipt, canPlot) {
    if (receipt?.token === retrospective?.token) return;
    retrospective = receipt;
    find("retrospective-evidence").hidden = !receipt;
    find("retrospective-plot-controls").hidden = !canPlot;
    ++retrospectivePlotRequest;
    find("retrospective-status").textContent = "";
    find("retrospective-plot-status").textContent = "";
    find("validation-threshold").value = "0.5";
    renderThreshold();
  }

  function renderThreshold() {
    const container = find("threshold-table");
    container.replaceChildren();
    if (!retrospective) return;
    const field = find("validation-threshold");
    const threshold = field.valueAsNumber;
    const valid = field.validity.valid && Number.isFinite(threshold);
    field.setAttribute("aria-invalid", String(!valid));
    const columns = ["Ligand", "Score", "Threshold", "Native outcome"];
    if (retrospective.source_bound) columns.push("View");
    const table = evidenceTable(columns);
    table.createCaption().textContent = "Last retrospective cohort";
    const body = table.createTBody();
    let active = 0;
    let decoy = 0;
    for (const entry of retrospective.rows) {
      const row = body.insertRow();
      const ligand = document.createElement("th");
      ligand.scope = "row";
      ligand.textContent = entry.label;
      row.append(ligand);
      const passes = valid && entry.score !== null && entry.score >= threshold;
      if (passes && entry.active) active++;
      if (passes && !entry.active) decoy++;
      row.insertCell().textContent = entry.score ?? "—";
      row.insertCell().textContent = entry.score === null ? "Unscored" :
        !valid ? "—" : passes ? "At or above" : "Below";
      row.insertCell().textContent = entry.diagnostic ?? entry.status.replaceAll("_", " ");
      if (retrospective.source_bound) {
        const select = document.createElement("button");
        select.type = "button";
        select.dataset.inputIndex = entry.input_index;
        select.textContent = "Select atoms";
        select.setAttribute("aria-label", `Select atoms for ${entry.label}`);
        row.insertCell().append(select);
      }
    }
    const counts = retrospective.counts;
    find("retrospective-plot").disabled = !valid || active + decoy === 0;
    find("threshold-summary").textContent = valid ?
      `${active} of ${counts.active} scored actives and ${decoy} of ${counts.decoy} scored decoys at or above · ${counts.unscored} unscored` :
      "Enter a score threshold from 0 to 1.";
    container.append(table);
  }

  find("validation-threshold").addEventListener("input", () => {
    ++retrospectivePlotRequest;
    find("retrospective-plot-status").textContent = "";
    renderThreshold();
  }, listen);
  find("retrospective-plot").addEventListener("click", () => {
    if (!retrospective) return;
    send("plot_retrospective_scores", {
      retrospective_token: retrospective.token,
      retrospective_plot_request: ++retrospectivePlotRequest,
      threshold: find("validation-threshold").valueAsNumber,
    });
  }, listen);
  find("threshold-table").addEventListener("click", event => {
    const button = event.target.closest("button[data-input-index]");
    if (!button || !retrospective) return;
    find("retrospective-status").textContent = "Selecting ligand atoms…";
    send("select_retrospective_ligand", {
      input_index: Number(button.dataset.inputIndex), retrospective_token: retrospective.token,
    });
  }, listen);

  function bindComparedSamples(prefix) {
    const element = field => find(`${prefix}-${field}`);
    const poses = bindPoseControls(`${prefix}-pose`, "prepare_compared_pose", `${prefix}-pose-status`);
    let samples = null;
    let offset = 0;
    let request = 0;
    let selection = null;

    function show(next) {
      samples = next;
      offset = 0;
      selection = null;
      ++request;
      element("detail").textContent = "";
      element("pose-status").textContent = "";
      poses.show(null);
      render();
    }

    function render() {
      const tableBox = element("table");
      tableBox.replaceChildren();
      const total = samples?.rows.length ?? 0;
      element("samples").hidden = total === 0;
      if (!total) return;
      const rows = samples.rows.slice(offset, offset + 20);
      const table = evidenceTable(["Input index", "Class", "Baseline", "Comparison"]);
      const body = table.createTBody();
      for (const sample of rows) {
        const row = body.insertRow();
        const name = document.createElement("th");
        name.scope = "row";
        name.textContent = sample.input_index;
        row.append(name);
        row.insertCell().textContent = sample.label ? "Active" : "Inactive";
        for (const role of ["baseline", "comparison"]) {
          const side = sample[role];
          const button = document.createElement("button");
          button.type = "button";
          button.dataset.arm = role;
          button.dataset.inputIndex = String(sample.input_index);
          button.textContent = side.score === null ? side.status : `${side.status} · ${side.score}`;
          button.setAttribute("aria-label", `Inspect ${role} evidence for input ${sample.input_index}`);
          row.insertCell().append(button);
        }
      }
      tableBox.append(table);
      element("range").textContent = evidenceRange({offset, rows, total});
      element("prev").disabled = offset === 0;
      element("next").disabled = offset + rows.length >= total;
    }

    for (const [button, step] of [["prev", -20], ["next", 20]]) {
      element(button).addEventListener("click", () => {
        offset += step;
        render();
      }, listen);
    }
    element("table").addEventListener("click", event => {
      const button = event.target.closest("button[data-arm]");
      if (!button || !samples) return;
      selection = {
        arm: button.dataset.arm, input_index: button.dataset.inputIndex,
        compared_token: samples.token,
      };
      poses.show(null);
      element("pose-status").textContent = "";
      element("detail").textContent = "Reading saved evidence…";
      send("inspect_compared_work", {
        ...selection, compared_work_request: ++request,
      });
    }, listen);

    element("poses").querySelector('[data-action="prepare_compared_pose"]').addEventListener("click", () => {
      if (!selection) return;
      element("pose-status").textContent = "";
      send("prepare_compared_pose", {
        ...selection, pose: value(`${prefix}-pose`), compared_work_request: ++request,
      });
    }, listen);

    return {
      show,
      closed: poses.closed,
      update(msg) {
        if (msg.compared_work_request !== request || msg.compared_token !== samples?.token) return;
        if (msg.compared_work_detail !== undefined) element("detail").textContent = msg.compared_work_detail;
        if (msg.compared_pose_views !== undefined) poses.show(msg.compared_pose_views);
        if (msg.compared_pose_error !== undefined) element("pose-status").textContent = msg.compared_pose_error;
      },
    };
  }

  function evidenceRange({offset, rows, total}) {
    if (!rows.length) return "No sites in this group";
    const first = offset + 1;
    const last = offset + rows.length;
    return `${first === last ? first : `${first}–${last}`} of ${total}`;
  }

  function evidenceInspector(prefix, interactive = true) {
    let page = null;
    let request = 0;
    const element = name => find(`${prefix}-${name}`);

    function render(next) {
      page = next;
      element("evidence").hidden = false;
      const {group, rows, status, fit_value, counts} = page;
      const fit = fit_value == null ? "unavailable" : Number(fit_value.toPrecision(6));
      element("outcome").textContent =
        `${status} · fit ${fit} · ${counts.assignments} assigned · ` +
        `${counts.missing} missing essential · ${counts.clashes} exclusion clashes`;
      element("group").value = group;
      element("range").textContent = evidenceRange(page);
      element("previous").disabled = page.previous_offset == null;
      element("next").disabled = page.next_offset == null;
      const container = element("table");
      container.replaceChildren();
      if (!rows.length) return;
      const columns = ["Query site", "Feature"];
      if (group !== "missing") columns.push(interactive ? "Ligand atoms" : "Local ligand atoms");
      if (group === "assignments") columns.push("Distance (nm)");
      const table = evidenceTable(columns);
      const body = table.createTBody();
      for (const row of rows) {
        const tr = body.insertRow();
        const button = (action, text, label) => {
          const button = document.createElement("button");
          button.type = "button";
          button.dataset.placedAction = action;
          button.dataset.evidenceIndex = String(row.evidence_index);
          button.textContent = text;
          button.setAttribute("aria-label", label);
          return button;
        };
        const site = tr.insertCell();
        site.textContent = row.site_index;
        if (interactive) site.append(" ", button("focus_placed_site", "Focus", `Focus evaluated query site ${row.site_index}`));
        tr.insertCell().textContent = row.features.join(", ");
        if (group !== "missing") {
          const atoms = tr.insertCell();
          if (row.atom_indices.length) {
            const label = group === "clashes"
              ? `Select clash atom ${row.atom_indices[0]}`
              : `Select atoms for query site ${row.site_index}`;
            atoms.textContent = row.atom_indices.join(", ");
            if (interactive) atoms.append(" ", button("select_placed_atoms", "Select", label));
          }
        }
        if (group === "assignments") tr.insertCell().textContent = Number(row.distance_nm.toPrecision(6));
      }
      container.append(table);
    }

    function act(action, values = {}) {
      if (!page) return;
      send(action, {
        evidence_source: prefix, placed_token: page.token, placed_request: request,
        group: page.group, ...values,
      });
    }

    function navigate(group, offset) {
      if (!page || offset == null) return;
      element("status").textContent = "Reading pose evidence…";
      ++request;
      act(interactive ? "page_placed_evidence" : "page_loo_evidence", {group, offset});
    }

    element("group").addEventListener("change", event => {
      navigate(event.target.value, 0);
    }, listen);
    for (const side of ["previous", "next"]) {
      element(side).addEventListener("click", () => {
        navigate(page?.group, page?.[side + "_offset"]);
      }, listen);
    }
    if (interactive) {
      find(`show-${prefix}-query`).addEventListener("click", () => act("show_placed_query"), listen);
      element("table").addEventListener("click", event => {
        const button = event.target.closest("button[data-placed-action]");
        if (button) act(button.dataset.placedAction, {evidence_index: Number(button.dataset.evidenceIndex)});
      }, listen);
    }

    return {
      update(msg) {
        const next = msg[`${prefix}_page`];
        if (next === null) {
          page = null;
          element("evidence").hidden = true;
          element("status").textContent = "";
          return;
        }
        const receivedRequest = msg[`${prefix}_request`];
        const fresh = next && receivedRequest == null && next.token !== page?.token;
        const requested = page && msg[`${prefix}_token`] === page.token &&
          receivedRequest === request;
        if (fresh || requested) {
          if (next) render(next);
          const status = msg[`${prefix}_status`];
          if (fresh || status !== undefined) element("status").textContent = status ?? "";
        }
      },
    };
  }

  const placedInspector = evidenceInspector("placed");
  const scoreInspector = evidenceInspector("score");

  function renderModelComparison(result) {
    modelComparison = result;
    find("model-comparison-results").hidden = !result;
    const container = find("model-comparison-table");
    container.replaceChildren();
    if (!result) {
      find("comparison").textContent = "";
      return;
    }
    const {scope, rows, names, counts, similarity, tolerance_nm} = result;
    find("comparison").textContent =
      `Reference: ${names.reference} · Candidate: ${names.candidate}\n` +
      `Center overlap ${similarity.toFixed(3)} · ${counts.pairs} matched pairs · ` +
      `${counts.reference} unpaired reference · ${counts.candidate} unpaired candidate · ` +
      `Tolerance ${Number(tolerance_nm.toPrecision(6))} nm`;
    find("model-comparison-scope").value = scope;
    find("model-comparison-previous").disabled = result.previous_offset == null;
    find("model-comparison-next").disabled = result.next_offset == null;
    find("model-comparison-range").textContent = evidenceRange(result);
    if (!rows.length) return;

    const roles = scope === "pairs" ? ["reference", "candidate"] : [scope];
    const titles = {reference: "Reference site", candidate: "Candidate site"};
    const columns = roles.map(role => titles[role]);
    if (scope === "pairs") columns.push("Distance (nm)");
    const table = evidenceTable(columns);
    const body = table.createTBody();
    for (const row of rows) {
      const tr = body.insertRow();
      for (const role of roles) {
        const site = row[role];
        const cell = tr.insertCell();
        const button = document.createElement("button");
        button.type = "button";
        button.dataset.comparisonRole = role;
        button.dataset.siteIndex = String(site.index);
        button.textContent = "Focus";
        button.setAttribute("aria-label", `Focus ${role} site ${site.index}`);
        cell.append(`${site.index} · ${site.features.join(", ")} `, button);
      }
      if (scope === "pairs") tr.insertCell().textContent = Number(row.distance_nm.toPrecision(6));
    }
    container.append(table);
  }

  function pageModelComparison(scope, offset) {
    if (!modelComparison || offset == null) return;
    find("model-comparison-status").textContent = "Reading comparison sites…";
    send("page_model_comparison", {
      model_comparison_request: ++modelComparisonRequest,
      comparison_token: modelComparison.token, scope, offset,
    });
  }

  find("model-comparison-scope").addEventListener("change", event => {
    pageModelComparison(event.target.value, 0);
  }, listen);
  for (const direction of ["previous", "next"]) {
    find(`model-comparison-${direction}`).addEventListener("click", () => {
      pageModelComparison(modelComparison?.scope, modelComparison?.[direction + "_offset"]);
    }, listen);
  }
  for (const button of queryAll("[data-show-comparison-model]")) {
    button.addEventListener("click", () => {
      if (!modelComparison) return;
      send("show_comparison_model", {
        model_comparison_request: modelComparisonRequest,
        comparison_token: modelComparison.token,
        role: button.dataset.showComparisonModel,
      });
    }, listen);
  }
  find("model-comparison-table").addEventListener("click", event => {
    const button = event.target.closest("button[data-comparison-role]");
    if (!modelComparison || !button) return;
    send("focus_comparison_site", {
      model_comparison_request: modelComparisonRequest,
      comparison_token: modelComparison.token,
      role: button.dataset.comparisonRole,
      site_index: Number(button.dataset.siteIndex),
    });
  }, listen);

  function bindPoseControls(field, action, status) {
    const group = find(`${field}s`);
    const destinations = [...group.querySelectorAll("[data-destination]")];
    const prepare = group.querySelector(`[data-action="${action}"]`);
    let state = { poses: [], handles: {}, destinations: [] };
    function update() {
      const previous = value(field);
      const choices = state.poses.map(pose => ({
        id: pose, label: pose === "original" ? "Original" : "Fitted",
      }));
      const selected = state.poses.includes(previous) ? previous : state.preferred ?? state.poses[0];
      fill(field, choices, selected);
      group.hidden = !choices.length || !state.destinations.length;
      find(`${field}-label`).textContent = state.label || "";
      const handle = state.handles[value(field)];
      prepare.disabled = !selected || Boolean(handle);
      for (const button of destinations) {
        button.hidden = !state.destinations.includes(button.dataset.destination);
        button.disabled = !handle;
      }
    }
    find(field).addEventListener("change", update, listen);
    for (const button of destinations) {
      button.addEventListener("click", async () => {
        const handle = state.handles[value(field)];
        if (!handle) return;
        button.disabled = true;
        try {
          const notice = await model.present_view(handle, button.dataset.destination);
          if (mounted) find(status).textContent = notice || "";
        } catch (error) {
          if (mounted) find(status).textContent = String(error);
        } finally {
          if (mounted) update();
        }
      }, listen);
    }
    return {
      show(next) {
        state = next ?? { poses: [], handles: {}, destinations: [] };
        update();
      },
      closed(id) {
        for (const [pose, handle] of Object.entries(state.handles)) {
          if (handle === id) delete state.handles[pose];
        }
        update();
      },
    };
  }
  const fitPoses = bindPoseControls("pose", "prepare_pose", "work-status");
  const savedPoses = bindPoseControls("saved-pose", "prepare_saved_pose", "saved-pose-status");
  const attachedComparison = bindComparedSamples("compared");
  const replayedComparison = bindComparedSamples("replayed-compared");
  const replayPoses = bindPoseControls("replay-pose", "prepare_replayed_pose", "replay-status");
  const looRounds = bindLooRounds();

  function bindLooRounds() {
    const pose = bindPoseControls("loo-pose", "prepare_loo_pose", "loo-view-status");
    const evidence = evidenceInspector("loo", false);
    let scope = null;
    let request = 0;
    let plotRequest = 0;
    const plot = find("loo-plot");

    function clearRound() {
      find("loo-select").hidden = true;
      find("loo-detail").textContent = "";
      find("loo-view-status").textContent = "";
      evidence.update({loo_page: null});
      pose.show(null);
    }

    function act(action) {
      if (!scope || value("loo-round") === "") return;
      find("loo-view-status").textContent = "";
      send(action, {
        input_index: Number(value("loo-round")),
        loo_run_token: scope.token, loo_round_request: ++request,
        pose: value("loo-pose"),
      });
    }

    find("loo-round").addEventListener("change", () => {
      clearRound();
      if (value("loo-round") === "") ++request;
      else act("inspect_loo_round");
    }, listen);
    plot.addEventListener("click", () => {
      if (!scope) return;
      find("loo-plot-status").textContent = "";
      send("plot_loo_rounds", {loo_run_token: scope.token, loo_plot_request: ++plotRequest});
    }, listen);
    find("loo-select").addEventListener("click", () => act("select_loo_ligand"), listen);
    find("loo-poses").querySelector('[data-action="prepare_loo_pose"]').addEventListener("click", () => act("prepare_loo_pose"), listen);

    return {
      show(next, canPlot) {
        if (scope?.token === next?.token) return;
        scope = next;
        ++request;
        ++plotRequest;
        find("loo-rounds").hidden = !scope;
        const rounds = scope?.rounds ?? [];
        const unscored = rounds.filter(row => row.fit == null).length;
        find("loo-plot-controls").hidden = !canPlot;
        plot.disabled = unscored === rounds.length;
        find("loo-plot-note").textContent = unscored
          ? `${unscored} of ${rounds.length} rounds have no recorded fit. Use Held-out ligand to inspect them.`
          : "";
        find("loo-plot-status").textContent = "";
        fill("loo-round", rounds, "", "Choose a held-out ligand");
        clearRound();
      },
      closed: pose.closed,
      update(msg) {
        if (msg.loo_plot_request !== undefined) {
          if (msg.loo_run_token === scope?.token && msg.loo_plot_request === plotRequest)
            find("loo-plot-status").textContent = msg.loo_plot_status;
          return;
        }
        if (msg.loo_round_request === undefined) {
          evidence.update(msg);
          return;
        }
        if (msg.loo_run_token !== scope?.token || msg.loo_round_request !== request) return;
        if (msg.loo_round_detail !== undefined) {
          find("loo-detail").textContent = msg.loo_round_detail;
          find("loo-select").hidden = !scope.source_bound;
        }
        if (msg.loo_page !== undefined) evidence.update({loo_page: msg.loo_page});
        if (msg.loo_pose_views !== undefined) pose.show(msg.loo_pose_views);
        if (msg.loo_view_status !== undefined) find("loo-view-status").textContent = msg.loo_view_status;
      },
    };
  }

  const trajectoryGroup = find("trajectory-view");
  const prepareTrajectory = trajectoryGroup.querySelector('[data-action="prepare_trajectory_view"]');
  const trajectoryButtons = [...trajectoryGroup.querySelectorAll('[data-trajectory-destination]')];
  function showTrajectory(receipt) {
    trajectoryView = receipt;
    trajectoryGroup.hidden = !receipt?.destinations.length;
    if (receipt) find(`trajectory-${receipt.slot}`).append(trajectoryGroup);
    prepareTrajectory.disabled = !receipt || Boolean(receipt.handle);
    for (const button of trajectoryButtons) {
      button.hidden = !receipt?.destinations.includes(button.dataset.trajectoryDestination);
      button.disabled = !receipt?.handle;
    }
    find("trajectory-status").textContent = "";
  }
  for (const button of trajectoryButtons) button.addEventListener("click", async () => {
    const result = trajectoryView;
    if (!result?.handle) return;
    button.disabled = true;
    let status = "";
    try {
      status = await model.present_view(result.handle, button.dataset.trajectoryDestination) || "";
    } catch (error) {
      status = String(error);
    } finally {
      if (mounted && trajectoryView === result) {
        button.disabled = false;
        find("trajectory-status").textContent = status;
      }
    }
  }, listen);

  const replayButton = query('[data-action="replay_recipe"]');
  const replayFields = [...queryAll("[data-replay-role]")];
  const replayedRanking = bindRankingChart("replayed-ranking", workKey => {
    replayRankedWorkKey = workKey;
    replayedWorkRecipe(null);
    replayPoses.show(null);
    find("replay-status").textContent = "";
    find("replayed-ranking-detail").textContent = "Reading saved work…";
    send("inspect_replayed_ranked_work", {
      work_key: workKey, replay_token: replayToken, replay_request: replayRequest,
      replay_rank_request: ++replayRankRequest,
    });
  });
  function showReplay(receipt) {
    replayToken = receipt?.token ?? null;
    replayRankedWorkKey = null;
    ++replayRankRequest;
    replayedRanking.show(receipt?.ranking);
    find("replayed-rank-plot").hidden = !receipt?.can_plot_ranking;
    find("replayed-rank-plot-status").textContent = "";
    replayedWorkRecipe(null);
    find("replayed-ranking-detail").textContent = "";
    find("replay-report").textContent = receipt?.text ?? "";
    const comparison = find("replay-comparison");
    comparison.replaceChildren();
    if (receipt?.comparison) renderRunComparison(receipt.comparison, comparison);
    replayedComparison.show(receipt?.comparison_samples);
    const models = receipt?.models ?? [];
    find("replay-models").hidden = !models.length;
    fill("replay-model", models, models[0]?.id);
    replayPoses.show(receipt?.pose_views);
    if (receipt?.trajectory_view) showTrajectory(receipt.trajectory_view);
    else if (trajectoryView?.slot === "replay") showTrajectory(null);
    find("replay-status").textContent = "";
  }
  function resetReplay() {
    ++replayRequest;
    showReplay(null);
    replayButton.disabled = !replayText;
  }
  let fileRead = 0;
  find("replay-file").addEventListener("change", async () => {
    const read = ++fileRead;
    replayText = null;
    resetReplay();
    find("replay-description").textContent = "";
    find("replay-paths").hidden = true;
    for (const field of replayFields) {
      field.hidden = true;
      field.querySelector("input").value = "";
    }
    const file = find("replay-file").files[0];
    if (!file) return;
    if (file.size > nativeJsonBytes) {
      find("replay-status").textContent = `Use Python to replay recipes larger than ${nativeJsonMiB} MiB.`;
      return;
    }
    try {
      const text = await file.text();
      const document = JSON.parse(text);
      if (!mounted || read !== fileRead) return;
      if (!["pharmacophoremt.viewer-recipe@1", "pharmacophoremt.viewer-source-recipe@1"].includes(document?.format)) {
        throw new Error("Choose a PharmacophoreMT recipe JSON file.");
      }
      replayText = text;
      find("replay-description").textContent = document.source
        ? "Replays the saved molecular operation using its captured source."
        : "Reads the exact saved screening evidence.";
      for (const field of replayFields) {
        const role = field.dataset.replayRole;
        field.hidden = !(document[role] || document.runs?.[role]);
      }
      find("replay-paths").hidden = replayFields.every(field => field.hidden);
      replayButton.disabled = false;
    } catch (error) {
      if (mounted && read === fileRead) find("replay-status").textContent = String(error);
    }
  }, listen);
  find("replay-base").addEventListener("input", resetReplay, listen);
  for (const field of replayFields) field.querySelector("input").addEventListener("input", resetReplay, listen);

  function downloadJson(text, name) {
    const url = URL.createObjectURL(new Blob([text], {type: "application/json"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  find("export-validation-evidence").addEventListener("click", () => {
    find("validation-file-status").textContent = "Preparing validation evidence…";
    send("export_validation_evidence", {validation_file_request: ++validationFileRequest});
  }, listen);
  find("validation-file").addEventListener("change", async () => {
    const file = find("validation-file").files[0];
    if (!file) return;
    const request = ++validationFileRequest;
    const status = find("validation-file-status");
    find("validation-file").value = "";
    if (file.size > nativeJsonBytes) {
      status.textContent = `Choose validation evidence JSON up to ${nativeJsonMiB} MiB.`;
      return;
    }
    status.textContent = "Verifying validation evidence…";
    try {
      const text = await file.text();
      if (mounted && request === validationFileRequest) {
        send("open_validation_evidence", {text, validation_file_request: request});
      }
    } catch (error) {
      if (mounted && request === validationFileRequest) status.textContent = String(error);
    }
  }, listen);

  function bindJsonDownload(field, name) {
    const button = find(field);
    let receipt = null;
    button.addEventListener("click", () => {
      if (!receipt) return;
      const text = typeof receipt === "string" ? receipt : JSON.stringify(receipt, null, 2) + "\\n";
      downloadJson(text, name);
    }, listen);
    return next => {
      receipt = next;
      button.hidden = !receipt;
    };
  }
  const workRecipe = bindJsonDownload("work-recipe", "pharmacophoremt-work.json");
  const replayedWorkRecipe = bindJsonDownload("replayed-work-recipe", "pharmacophoremt-work.json");
  const comparisonRecipe = bindJsonDownload("comparison-recipe", "pharmacophoremt-comparison.json");
  const sourceRecipe = bindJsonDownload("source-recipe", "pharmacophoremt-source.json");
  const preparedExportReceipt = bindJsonDownload("prepared-export-receipt", "pharmacophoremt-export.json");
  find("copy-recipe").addEventListener("click", async () => {
    const source = find("recipe");
    try {
      await navigator.clipboard.writeText(source.value);
      if (mounted) find("work-status").textContent = "Python recipe copied.";
    } catch {
      if (mounted) {
        source.focus();
        source.select();
        find("work-status").textContent = "Copy the selected Python recipe.";
      }
    }
  }, listen);

  function showGeometry() {
    const geo = value("geometry");
    for (const label of queryAll("[data-geometry]")) {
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
    find("place-site").disabled = find("center").disabled;
  }
  find("geometry").addEventListener("change", showGeometry, listen);
  find("anchor").addEventListener("change", showGeometry, listen);
  const reviewTasks = ["review_build", "review_evaluate", "review_receptor", "review_complex",
    "review_consensus", "review_rigid_pose", "review_frame_scores"];
  let hasMolecularSource = false;
  const sourceMethods = page === "build" ? [
    ["review_build", "Ligand"], ["review_consensus", "Ligand consensus"],
    ["review_receptor", "Receptor region"], ["review_complex", "Stored interactions"],
  ] : [
    ["review_evaluate", "Placed pose"], ["review_rigid_pose", "Rigid fitting"],
    ["review_frame_scores", "Structure scores"],
  ];
  const sourceMethod = find("source-method");
  for (const [id, label] of sourceMethods) sourceMethod.add(new Option(label, id));
  function applySourceMethod() {
    for (const field of queryAll("[data-source-fields]")) field.hidden = field.dataset.sourceFields !== sourceMethod.value;
    for (const id of reviewTasks) {
      const button = query(`[data-action="${id}"]`);
      button.hidden = id !== sourceMethod.value;
      button.classList.toggle("pharmt-primary", !button.hidden && confirm.disabled);
    }
  }
  applySourceMethod();
  for (const id of ["source-method", "selection", "state", "state-index", "model", "source-snapshot",
    "donor-offsets", "aromatic-offsets", "projection-radius", "max-models", "interaction-names",
    "ligands", "consensus-method", "aligned-frame", "min-support", "consensus-tolerance",
    "pose-trials", "conformer-frames"]) {
    find(id).addEventListener("input", () => {
      reviewRequest += 1;
      confirm.disabled = true;
      reviewToken = null;
      if (id === "source-method") find("result").textContent = "";
      applySourceMethod();
    }, listen);
  }
  function updateConsensusControls() {
    find("aligned-frame").closest("label").hidden = value("consensus-method") === "rigid";
  }
  find("consensus-method").addEventListener("change", updateConsensusControls, listen);
  updateConsensusControls();
  const send = (id, payload) => model.send({ type: "action", id, payload });
  function resetValidationReview() {
    ++validationRequest;
    validationToken = null;
    runValidation.disabled = true;
    find("validation-plan").textContent = "";
    const loo = value("validation-kind") === "loo";
    find("validation-decoys-group").hidden = loo;
    find("validation-loo-options").hidden = !loo;
  }
  for (const id of ["model", "validation-kind", "validation-actives", "validation-decoys", "validation-aligned", "validation-sites"]) {
    find(id).addEventListener("input", resetValidationReview, listen);
  }
  for (const id of ["baseline-run", "comparison-run", "run-criterion"]) {
    find(id).addEventListener("change", resetRunComparison, listen);
  }
  find("work-criterion").addEventListener("change", resetSavedWork, listen);
  find("work-item").addEventListener("change", () => {
    ++workRequest;
    workRecipe(null);
    savedPoses.show(null);
    find("work-detail").textContent = "";
    find("saved-pose-status").textContent = "";
  }, listen);
  let cohortSelection = 0;
  find("cohort-file").addEventListener("change", async () => {
    const selection = ++cohortSelection;
    const file = find("cohort-file").files[0];
    cohortText = null;
    resetRunComparison();
    if (!file) return;
    if (file.size > 256 * 1024) {
      find("run-comparison").textContent = "Choose a JSON file up to 256 KiB, or compare from Python.";
      return;
    }
    try {
      const text = await file.text();
      if (mounted && selection === cohortSelection) {
        cohortText = text;
        updateRunComparison();
      }
    } catch (error) {
      if (mounted && selection === cohortSelection) find("run-comparison").textContent = String(error);
    }
  }, listen);
  const preparedSection = find("prepared").closest("details");
  preparedSection.addEventListener("toggle", () => {
    const id = value("prepared");
    if (page === "screening" && preparedSection.open && id) send("prepared_status", {prepared_id: id});
  }, listen);
  function resetPrepared() {
    preparedReview = null;
    preparedState = null;
    find("prepared-plan").textContent = "";
    find("prepared-progress").textContent = "";
    find("prepared-start-status").textContent = "";
    find("prepared-export-status").textContent = "";
    preparedExportReceipt(null);
  }
  find("prepared").addEventListener("change", () => {
    resetPrepared();
    updatePreparedControls();
    if (value("prepared")) send("prepared_status", {prepared_id: value("prepared")});
  }, listen);
  const preparedPoll = page === "screening" ? setInterval(() => {
    const id = value("prepared");
    if (id && preparedState?.active && id === preparedState.run_id && preparedSection.open) {
      send("prepared_status", {prepared_id: id});
    }
  }, 2000) : null;
  find("file").addEventListener("change", async () => {
    const file = find("file").files[0];
    if (!file) return;
    if (file.size > nativeJsonBytes) {
      find("work-status").textContent = `Use Python to open native files larger than ${nativeJsonMiB} MiB.`;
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
  const bindingImport = find("import-binding-site");
  bindingImport.addEventListener("click", async () => {
    const status = find("binding-site-status");
    const files = [find("binding-site-file").files[0], find("binding-hypothesis-file").files[0]];
    if (files.some(file => !file || !file.size || file.size > 2 * 1024**2)) {
      status.textContent = "Choose both JSON documents, each up to 2 MiB.";
      return;
    }
    bindingImport.disabled = true;
    status.textContent = "Checking the saved association…";
    try {
      const decoder = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});
      const [site_json, hypothesis_json] = await Promise.all(files.map(async file =>
        decoder.decode(await file.arrayBuffer())
      ));
      if (mounted) send("import_binding_site", {site_json, hypothesis_json});
    } catch (error) {
      if (mounted) status.textContent = String(error);
    } finally {
      if (mounted) bindingImport.disabled = false;
    }
  }, listen);
  for (const button of queryAll('[data-action]:not([data-action="prepare_compared_pose"], [data-action="prepare_loo_pose"])')) {
    button.addEventListener("click", () => {
      const id = button.dataset.action;
      const payload = {
        model_id: value("model") || null, overlay_id: value("overlay") || null,
        run_id: value("run") || null,
        prepared_id: value("prepared") || null,
      };
      if (id === "replay_recipe") {
        resetReplay();
        payload.replay_request = replayRequest;
        payload.text = replayText;
        payload.base_dir = value("replay-base").trim() || ".";
        payload.paths = Object.fromEntries(replayFields.filter(field => !field.hidden)
          .map(field => [field.dataset.replayRole, field.querySelector("input").value.trim()])
          .filter(([, path]) => path));
        find("replay-report").textContent = "Verifying recipe assets…";
      }
      if (id === "prepare_trajectory_view") payload.trajectory_token = trajectoryView?.token;
      if (id === "plot_replayed_ranking") Object.assign(payload, {
        replay_request: replayRequest, replay_token: replayToken,
        replay_rank_request: ++replayRankRequest, pose: value("replayed-rank-plot-pose"),
      });
      if (id === "prepare_replayed_pose" || id === "show_replayed_model") {
        payload.replay_request = replayRequest;
        payload.replay_token = replayToken;
        payload.pose = value("replay-pose");
        payload.result_index = optional("replay-model");
        if (id === "prepare_replayed_pose" && replayRankedWorkKey !== null) Object.assign(payload, {
          work_key: replayRankedWorkKey, replay_rank_request: ++replayRankRequest,
        });
      }
      if (id === "save_project" || id === "open_project") {
        Object.assign(payload, {
          path: value("project-path").trim(),
          query_path: value("project-query").trim() || null,
          run_path: value("project-run").trim() || null,
          session_path: value("project-session").trim() || null,
          session_overlay_id: value("project-overlay") || null,
          show: !find("project-keep-overlay").checked,
        });
        showProjectView(null);
        find("project-status").textContent = "Verifying project files…";
      }
      if (id === "show_model") {
        payload.overlay_opacity = optional("overlay-opacity");
        payload.fill_aromatic_disks = find("fill-disks").checked;
      }
      if (["hide_overlay_site", "show_overlay_site", "focus_overlay_site"].includes(id)) {
        payload.site_index = optional("overlay-site");
        find("overlay-status").textContent = "";
      }
      if (id === "start_prepared") {
        payload.prepared_review = preparedReview;
        payload.max_confirmations = optional("prepared-limit");
        preparedReview = null;
        updatePreparedControls();
      }
      if (id === "review_prepared" || id === "start_prepared") {
        find("prepared-start-status").textContent = "";
      }
      if (id === "open_prepared") {
        payload.path = value("prepared-folder").trim();
        payload.local_execution = find("prepared-local").checked;
        find("prepared-open-status").textContent = "Reading the saved request…";
      }
      if (id === "export_prepared") {
        payload.path = value("prepared-output").trim();
        payload.file_format = value("prepared-format");
        preparedExportReceipt(null);
        find("prepared-export-status").textContent = "Writing confirmed results…";
      }
      if (id === "compare_saved") {
        attachedComparison.show(null);
        Object.assign(payload, {
          baseline_id: value("baseline-run"), comparison_id: value("comparison-run"),
          score_method: value("run-criterion"), cohort_text: cohortText,
          saved_comparison_request: ++comparisonRequest,
        });
        comparing = true;
        comparisonRecipe(null);
        find("run-comparison").textContent = "Comparing saved runs…";
        updateRunComparison();
      }
      if (["page_saved_work", "rank_saved_work", "inspect_saved_work", "prepare_saved_pose"].includes(id)) {
        payload.saved_work_request = beginSavedWork(id === "prepare_saved_pose");
        if (id === "page_saved_work") {
          attachedRanking.show(null);
          const step = Number(button.dataset.pageStep);
          payload.offset = step > 0 ? workPage.next_offset : step < 0 ? Math.max(0, workPage.offset - workPage.limit) : 0;
          payload.status = value("work-filter") || null;
          payload.source_key = value("work-source") || null;
        } else if (id === "rank_saved_work") {
          attachedRanking.show(null);
          payload.score_method = value("work-criterion");
        } else {
          payload.work_key = value("work-item");
          attachedRanking.mark(payload.work_key);
          if (id === "prepare_saved_pose") payload.pose = value("saved-pose");
        }
      }
      if (id === "plot_saved_work") Object.assign(payload, {
        score_method: value("work-criterion"), pose: value("rank-plot-pose"),
        saved_work_request: workRequest,
      });
      if (id === "review_validation") {
        const lines = field => value(field).split("\\n").map(line => line.trim()).filter(Boolean);
        Object.assign(payload, {
          kind: value("validation-kind"), actives: lines("validation-actives"),
          decoys: value("validation-kind") === "loo" ? [] : lines("validation-decoys"),
          aligned_frame: find("validation-aligned").checked,
          min_sites: optional("validation-sites"), validation_request: ++validationRequest,
        });
        validationToken = null;
        runValidation.disabled = true;
      }
      if (id === "run_validation") {
        payload.validation_review = validationToken;
        payload.validation_request = ++validationRequest;
        validationToken = null;
        runValidation.disabled = true;
        find("validation-plan").textContent = "Running validation…";
      }
      if (reviewTasks.includes(id) || id === "inspect_chemistry")
        Object.assign(payload, sourceFields());
      if (reviewTasks.includes(id)) {
        payload.review_request = ++reviewRequest;
        payload.source_snapshot = value("source-snapshot").trim() || null;
        sourceRecipe(null);
        if (trajectoryView?.slot === "capture") showTrajectory(null);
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
      if (id === "review_consensus") Object.assign(payload, {
        selections: value("ligands").split("\\n").map(x => x.trim()).filter(Boolean),
        method: value("consensus-method"), aligned_frame: find("aligned-frame").checked,
        min_support: optional("min-support"), distance_tolerance: value("consensus-tolerance").trim(),
      });
      if (id === "review_rigid_pose") Object.assign(payload, {
        max_trials: optional("pose-trials"), conformer_frames: value("conformer-frames").trim(),
      });
      if (id === "prepare_pose") payload.pose = value("pose");
      if (id === "compare_models") {
        renderModelComparison(null);
        find("model-comparison-status").textContent = "Comparing models…";
        Object.assign(payload, {
          model_comparison_request: ++modelComparisonRequest,
          candidate: value("candidate"), shared_frame: find("shared-frame").checked,
          distance_tolerance: value("model-tolerance").trim(),
        });
      }
      if (id === "confirm_source") {
        payload.review = reviewToken;
        payload.review_request = reviewRequest;
        confirm.disabled = true;
        reviewToken = null;
      }
      if (id === "add_site" || id === "place_site") Object.assign(payload, sourceFields(), {
        name: value("name").trim() || null, geometry: value("geometry"), feature: value("feature"),
        anchor: find("anchor").checked && !find("anchor").disabled,
        extend: find("extend").checked, center: value("center"), end: value("end"),
        direction: value("direction"), unit: value("unit"),
        radius: optional("radius"), sigma: optional("sigma"),
      });
      if (id === "place_site") Object.assign(payload, {
        plane_point: value("plane-point"), plane_normal: value("plane-normal"),
        canvas: value("placement-canvas"),
      });
      if (id === "edit_model") Object.assign(payload, {
        name: value("variant-name").trim() || null,
        site_index: optional("site-index"), radius: optional("edit-radius"),
        weight: optional("edit-weight"), essential: value("essential") || null,
      });
      send(id, payload);
    }, listen);
  }
  showGeometry();
  updatePreparedControls();
  find("model").addEventListener("change", () => {
    if (workspaceDraft) workspaceDraft.model = value("model");
  }, listen);
  if (page === "models") find("model-filter").addEventListener("input", () => {
    saveDraft();
    renderModels();
  }, listen);
  renderBtn.addEventListener("click", onRender);
  clearBtn.addEventListener("click", onClear);
  model.on("msg:custom", onState);

  model.send({ type: "action", id: "refresh_pharmacophore", payload: {} });
  applyState(state);
  return () => {
    saveDraft();
    mounted = false;
    clearInterval(preparedPoll);
    actions.abort();
    model.off("msg:custom", onState);
    renderBtn.removeEventListener("click", onRender);
    clearBtn.removeEventListener("click", onClear);
  };
}
export default { render };
""".replace("__NATIVE_JSON_MIB__", str(_NATIVE_JSON_MIB))

_CSS = """
.pharmt-panel {
  --pharmt-text: #f4f4f5;
  --pharmt-muted: rgba(244, 244, 245, .74);
  --pharmt-border: rgba(255, 255, 255, .10);
  --pharmt-accent: #a5b4fc;
  display: grid;
  gap: 10px;
  min-width: 0;
  padding: 2px 4px 8px 0;
  color: var(--pharmt-text);
  color-scheme: dark;
  font: inherit;
  font-size: 12px;
  line-height: 1.4;
}
.pharmt-panel *, .pharmt-panel *::before { box-sizing: border-box; }
.pharmt-panel :is(p, pre, ul) { margin: 0; }
.pharmt-panel :is(.pharmt-card, .pharmt-task, .pharmt-stack, .pharmt-inspector) {
  display: grid;
  gap: 8px;
  min-width: 0;
}
.pharmt-panel .pharmt-card {
  padding: 10px;
  border: 1px solid var(--pharmt-border);
  border-radius: 8px;
  background: rgba(255, 255, 255, .03);
}
.pharmt-panel .pharmt-task { border-top: 1px solid var(--pharmt-border); padding-top: 8px; }
.pharmt-panel details { min-width: 0; }
.pharmt-panel details:not([open]) > :not(summary) { display: none; }
.pharmt-panel details[open] > summary { margin-bottom: 6px; }
.pharmt-panel details[open] > :not(summary) + :not(summary) { margin-top: 6px; }
.pharmt-panel summary { cursor: pointer; font-weight: 600; }
.pharmt-panel .pharmt-fields {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
  gap: 8px;
  align-items: end;
  min-width: 0;
}
.pharmt-panel label { display: grid; gap: 4px; min-width: 0; }
.pharmt-panel label:has(input[type="checkbox"]) { display: flex; align-items: center; gap: 6px; }
.pharmt-panel :is(button, input, select, textarea) { font: inherit; color: inherit; min-width: 0; }
.pharmt-panel :is(input:not([type="checkbox"]), select, textarea) {
  width: 100%;
  padding: 4px 6px;
  border: 1px solid var(--pharmt-border);
  border-radius: 6px;
  background: rgba(255, 255, 255, .04);
}
.pharmt-panel input[type="checkbox"] { margin: 0; accent-color: var(--pharmt-accent); }
.pharmt-panel option { background: #25262d; color: var(--pharmt-text); }
.pharmt-panel button {
  justify-self: start;
  min-height: 24px;
  padding: 4px 8px;
  border: 1px solid var(--pharmt-border);
  border-radius: 6px;
  background: rgba(255, 255, 255, .06);
  cursor: pointer;
}
.pharmt-panel button.pharmt-primary { border-color: rgba(165, 180, 252, .42); background: rgba(129, 140, 248, .18); }
.pharmt-panel button:not(:disabled):hover { background: rgba(255, 255, 255, .13); }
.pharmt-panel :disabled { opacity: .48; cursor: not-allowed; }
.pharmt-panel :focus-visible { outline: 2px solid var(--pharmt-accent); outline-offset: 1px; }
.pharmt-panel :is(.pharmt-actions, .pharmt-list-row) { display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }
.pharmt-panel .pharmt-note, .pharmt-panel [role="status"] { color: var(--pharmt-muted); overflow-wrap: anywhere; }
.pharmt-panel .pharmt-report { white-space: pre-wrap; overflow-wrap: anywhere; }
.pharmt-panel :is([role="status"], pre, .pharmt-list, .pharmt-stack):empty { display: none; }
.pharmt-panel .pharmt-status--error { color: #fca5a5; }
.pharmt-panel .pharmt-status--ok { color: #86efac; }
.pharmt-panel .pharmt-list { list-style: none; padding: 0; min-width: 0; }
.pharmt-panel .pharmt-list li { border-bottom: 1px solid var(--pharmt-border); }
.pharmt-panel .pharmt-list-row { padding: 4px 6px; }
.pharmt-panel .pharmt-row-title { flex: 1 1 8rem; text-align: left; overflow-wrap: anywhere; }
.pharmt-panel button.pharmt-row-title { border-color: transparent; background: transparent; font-weight: 600; }
.pharmt-panel .pharmt-selected > .pharmt-list-row {
  background: rgba(165, 180, 252, .10);
  box-shadow: inset 2px 0 var(--pharmt-accent);
}
.pharmt-panel .pharmt-inspector { margin: 0 6px 6px 14px; }
.pharmt-panel .pharmt-inspector .pharmt-list-row { padding-inline: 0; }
.pharmt-panel pre { font: inherit; white-space: pre-wrap; overflow-wrap: anywhere; }
.pharmt-panel .pharmt-ranking-bars { list-style: none; padding: 0; display: grid; gap: 4px; }
.pharmt-panel .pharmt-ranking-bars button {
  width: 100%; display: grid; grid-template-columns: minmax(0, 1fr) minmax(2.5rem, 1.5fr) max-content;
  align-items: center; gap: 6px; text-align: left;
}
.pharmt-panel .pharmt-ranking-bars button[aria-current] { border-color: var(--pharmt-accent); }
.pharmt-panel .pharmt-ranking-bars span:first-child { overflow-wrap: anywhere; }
.pharmt-panel .pharmt-ranking-bars meter { width: 100%; }
.pharmt-panel :is(#pharmt-run-comparison, .pharmt-comparison-table, .pharmt-evidence-table) { min-width: 0; overflow-x: auto; }
.pharmt-panel :is(#pharmt-run-comparison, .pharmt-comparison-table, .pharmt-evidence-table) table {
  border-collapse: collapse; width: 100%; margin-block: 6px; font-variant-numeric: tabular-nums;
}
.pharmt-panel table caption { text-align: left; font-weight: 600; }
.pharmt-panel table :is(th, td) { text-align: left; padding: 4px; border-bottom: 1px solid var(--pharmt-border); }
.pharmt-panel table th { color: var(--pharmt-muted); }
.pharmt-panel [hidden] { display: none !important; }
"""


class PharmacophMTPharmacophorePanel(AddonPanelWidget):
    _esm: str = _ESM.replace("__PHARMT_PAGE__", "models")
    _css: str = _CSS
    read_only_actions = (
        "refresh_pharmacophore",
        "inspect_model",
        "compare_models",
        "page_model_comparison",
        "page_placed_evidence",
        "inspect_saved",
        "page_saved_work",
        "rank_saved_work",
        "inspect_saved_work",
        "inspect_ranked_work",
        "compare_saved",
        "inspect_compared_work",
        "replay_recipe",
        "inspect_replayed_ranked_work",
        "inspect_loo_round",
        "page_loo_evidence",
        "export_validation_evidence",
        "open_validation_evidence",
        "prepared_status",
    )

    def on_mount(self, view: Any) -> None:
        runtime = ensure_runtime(view)
        self.push_state(self._build_state(runtime))
        workspace = view.addons.pharmacophoremt
        self._inspection = workspace._last_studio_fit
        workspace._panels.add(self)
        if callable(getattr(view, "on_frame_change", None)):
            self._frame_callback = lambda _event: self._send_frame_score(workspace)
            view.on_frame_change(self._frame_callback)

    def on_unmount(self, view: Any) -> None:
        view.addons.pharmacophoremt._panels.discard(self)
        callback = getattr(self, "_frame_callback", None)
        if callback is not None:
            view.off_frame_change(callback)
            self._frame_callback = None
        self._release_pose_views(view)
        self._release_saved_poses(view)
        self._saved_ranking = None
        self._release_compared_pose(view, getattr(self, "_compared_run", None))
        self._compared_run = None
        self._release_replay(view)
        self._release_loo_selection(view)
        self._discard_trajectory(view)
        self._discard_project_view(view)
        self._inspection = None
        self._review = None
        self._prepared_review = None
        self._validation_review = None

    def handle_action(self, view: Any, action_id: str, payload: dict) -> None:
        runtime = ensure_runtime(view)

        if action_id == "refresh_pharmacophore":
            self.push_state(self._build_state(runtime))
            workspace = view.addons.pharmacophoremt
            report = workspace.project.last_report() or {}
            overlay = report.get("overlay_id")
            selection = {}
            if overlay in workspace._overlays:
                selection = dict(
                    selected=report["model_id"],
                    overlay=overlay,
                    selected_run=report["attachment_id"],
                )
            if workspace._last_panel_model_comparison is not None:
                selection["model_comparison_page"] = self._model_comparison_page(
                    workspace._last_panel_model_comparison
                )
            if workspace._last_panel_evaluation_scope is not None:
                selection["placed_page"] = self._placed_evidence_page(workspace)
            self._refresh_workspace(workspace, **selection)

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
                "label": (
                    f"{model.name or 'Untitled'} · {model.n_interaction_sites} "
                    f"{'site' if model.n_interaction_sites == 1 else 'sites'}"
                ),
            }
            for key, model in workspace._models.items()
        ]
        overlays = [
            {
                "id": key,
                "label": overlay["name"],
                "site_indices": sorted(
                    {
                        record["index"]
                        for record in overlay["records"]
                        if record["index"] < 30
                    }
                ),
            }
            for key, overlay in workspace._overlays.items()
        ]
        runs = []
        for key, run in workspace._saved_runs.items():
            execution = run["configuration"]["context"].get("execution")
            method = (
                execution.get("score_method") if isinstance(execution, dict) else None
            )
            runs.append(
                {
                    "id": key,
                    "label": run["label"],
                    "score_method": f"{method}@1" if isinstance(method, str) else None,
                }
            )
        prepared_runs = [
            {"id": key, "label": run.name}
            for key, run in workspace._prepared_runs.items()
        ]
        if getattr(self, "_inspection", None) and "pose_views" not in state:
            state["pose_views"] = self._pose_views(workspace._view())
        validation = workspace._last_panel_validation
        if validation is not None:
            state.setdefault("validation_report", validation["presentation"])
            evidence = workspace._last_panel_validation_scope["evidence"]
            selected = getattr(self, "_loo_selection", None)
            if selected is not None and selected["run_token"] != evidence["token"]:
                self._release_loo_selection(workspace._view())
            is_loo = validation["method"] == "loo"
            state["retrospective_evidence"] = None if is_loo else evidence
            state["loo_evidence"] = evidence if is_loo else None
        if "project_status" not in state:
            report = workspace.project.last_report()
            if report is not None:
                state["project_status"] = self._project_status(report)
        if (evaluation := workspace._last_panel_evaluation) is not None:
            report = evaluation["report"]
            state["last_placed"] = (
                f"Last placed evaluation · {evaluation['model_name']} · {report['status']}"
                f" · structure {report['structure_index']}\nQuery SHA-256 {evaluation['query_sha256']}"
            )
        scores = self._structure_score_state(workspace)
        if "score_request" in state and scores["score_page"] is not None:
            del scores["score_page"]
        self.send(
            {
                "type": "phmt-workspace",
                "panel_scope": workspace._panel_scope,
                "has_molecular_source": getattr(workspace._view(), "molsys", None)
                is not None,
                "models": models,
                "overlays": overlays,
                "runs": runs,
                "prepared_runs": prepared_runs,
                "site_placement_available": getattr(
                    workspace._view().addons.manager, "point_placement", None
                )
                is not None,
                "site_picking_available": workspace.scene._supports_site_picking(
                    workspace._view()
                ),
                "site_centers_active": workspace.scene._site_centers is not None,
                "picked_site": workspace.scene.last_picked_site(),
                "result_plots_available": getattr(
                    workspace._view().addons.manager, "result_plots", None
                )
                is not None,
                **scores,
                **state,
            }
        )

    def _workspace_action(self, view, action, values):
        workspace = view.addons.pharmacophoremt
        try:
            self._perform(view, workspace, action, values)
        except Exception as exc:
            if action == "place_site":
                self._refresh_workspace(workspace, placement_status=str(exc)[:1000])
                return
            if action in {"show_site_centers", "clear_site_centers"}:
                self._refresh_workspace(workspace, site_center_status=str(exc)[:1000])
                return
            if action == "import_binding_site":
                self._refresh_workspace(workspace, binding_site_status=str(exc)[:1000])
                return
            if action in _PLACED_EVIDENCE_ACTIONS:
                prefix = (
                    "score" if values.get("evidence_source") == "score" else "placed"
                )
                self._refresh_workspace(
                    workspace,
                    **{
                        f"{prefix}_token": values.get("placed_token"),
                        f"{prefix}_request": values.get("placed_request"),
                        f"{prefix}_status": str(exc)[:1000],
                    },
                )
                return
            if action in _MODEL_COMPARISON_ACTIONS:
                self._refresh_workspace(
                    workspace,
                    model_comparison_request=values.get("model_comparison_request"),
                    model_comparison_status=str(exc)[:1000],
                )
                return
            if action == "focus_overlay_site":
                self._refresh_workspace(workspace, overlay_status=str(exc)[:1000])
                return
            if action == "open_prepared":
                self._refresh_workspace(workspace, prepared_open_status=str(exc)[:1000])
                return
            if action == "start_prepared":
                status = str(exc)[:1000]
                if values.get("prepared_review"):
                    status += " Review the plan again to retry."
                self._refresh_workspace(
                    workspace,
                    prepared_start_id=values.get("prepared_id"),
                    prepared_start_status=status,
                )
                return
            if action == "export_prepared":
                self._refresh_workspace(
                    workspace,
                    prepared_export_id=values.get("prepared_id"),
                    prepared_export_status=str(exc)[:1000],
                    prepared_export=None,
                )
                return
            if action == "prepare_trajectory_view":
                self._refresh_workspace(
                    workspace,
                    trajectory_token=values.get("trajectory_token"),
                    trajectory_error=str(exc)[:1000],
                )
                return
            if action in _RECIPE_ACTIONS:
                detail = {
                    "inspect_replayed_ranked_work": "replay_rank_detail",
                    "plot_replayed_ranking": "replay_rank_plot_status",
                }.get(action, "replay_status")
                self._refresh_workspace(
                    workspace,
                    **self._replay_action_state(values),
                    **{detail: str(exc)[:1000]},
                    **(
                        {"replay_result": {"text": "Recipe could not be replayed."}}
                        if action == "replay_recipe"
                        else {}
                    ),
                )
                return
            if action in {"save_project", "open_project"}:
                self._refresh_workspace(
                    workspace, project_status=str(exc)[:1000], project_view=None
                )
                return
            if action in {"review_validation", "run_validation"}:
                self._validation_review = None
                self._refresh_workspace(
                    workspace,
                    validation_request=values.get("validation_request"),
                    validation_plan=str(exc)[:1000],
                )
                return
            if action in {"plot_retrospective_scores", "select_retrospective_ligand"}:
                field = (
                    "retrospective_plot_status"
                    if action == "plot_retrospective_scores"
                    else "retrospective_status"
                )
                self._refresh_workspace(
                    workspace,
                    **self._retrospective_action_state(values),
                    **{field: str(exc)[:1000]},
                )
                return
            if action in _LOO_ACTIONS:
                fields = self._loo_action_state(action, values)
                key = {
                    "page_loo_evidence": "loo_status",
                    "plot_loo_rounds": "loo_plot_status",
                }.get(action, "loo_view_status")
                self._refresh_workspace(workspace, **fields, **{key: str(exc)[:1000]})
                return
            if action in _VALIDATION_FILE_ACTIONS:
                self._refresh_workspace(
                    workspace,
                    validation_file_request=values.get("validation_file_request"),
                    validation_file_status=str(exc)[:1000],
                )
                return
            if action == "compare_saved":
                self._refresh_workspace(
                    workspace,
                    saved_comparison_request=values.get("saved_comparison_request"),
                    saved_comparison_error=str(exc)[:1000],
                )
                return
            if action in _COMPARED_WORK_ACTIONS:
                field = (
                    "compared_pose_error"
                    if action == "prepare_compared_pose"
                    else "compared_work_detail"
                )
                self._refresh_workspace(
                    workspace,
                    compared_token=values.get("compared_token"),
                    compared_work_request=values.get("compared_work_request"),
                    **{field: str(exc)[:1000]},
                )
                return
            if action in _SAVED_WORK_ACTIONS:
                field = {
                    "prepare_saved_pose": "saved_pose_error",
                    "plot_saved_work": "rank_plot_status",
                }.get(action, "saved_work_detail")
                self._refresh_workspace(
                    workspace,
                    saved_work_request=values.get("saved_work_request"),
                    **{field: str(exc)[:1000]},
                )
                return
            message = str(exc)[:1000]
            result = {"result": message} if action == "confirm_source" else {}
            self._refresh_workspace(
                workspace,
                message=message,
                review=None,
                review_request=values.get("review_request"),
                **result,
            )

    def _perform(self, view, workspace, action, values):
        model_id = values.get("model_id")
        overlay = values.get("overlay_id")
        state = {}
        if action == "open_model":
            text = values["text"]
            if (
                not isinstance(text, str)
                or len(text.encode("utf-8")) > _NATIVE_JSON_BYTES
            ):
                raise ValueError(
                    f"Open a native JSON file of up to {_NATIVE_JSON_MIB} MiB here, or use Python."
                )
            model_id = workspace.models.import_json(text)
            state = self._shown(workspace, model_id)
        elif action == "import_binding_site":
            model_id = workspace.models.import_binding_site(
                values["site_json"], values["hypothesis_json"]
            )
            report = workspace.models.describe(model_id)["binding_site"]
            state = {
                "selected": model_id,
                "sites": "",
                "binding_site_status": self._binding_site_summary(report),
            }
        elif action in {"save_project", "open_project"}:
            state = self._project_action(workspace, action, values)
        elif action == "show_registered_model":
            workspace.scene._show_registered_model(self._selected(model_id))
            state = self._shown(workspace, model_id)
        elif action == "show_model":
            opacity = values.get("overlay_opacity")
            workspace.scene.show(
                self._selected(model_id),
                alpha=DEFAULT_SITE_ALPHA if opacity is None else opacity,
                fill_aromatic_disks=values.get("fill_aromatic_disks", False),
            )
            state = self._shown(workspace, model_id)
        elif action == "show_site_centers":
            workspace.scene.show_site_centers(self._selected(model_id))
        elif action == "clear_site_centers":
            workspace.scene.clear_site_centers()
        elif action == "inspect_model":
            summary = workspace.models.describe(self._selected(model_id))
            sites = [
                f"{index}. {', '.join(site['features'])} · {site['shape']} · "
                f"{'essential' if site['essential'] else 'optional'} · weight {site['weight']:g}"
                + (
                    f" · supported by {', '.join(site['supporting_ligands'][:8])}"
                    if site.get("supporting_ligands")
                    else ""
                )
                for index, site in enumerate(summary["sites"][:30])
            ]
            if summary["n_sites"] > len(sites):
                sites.append(
                    f"Showing {len(sites)} of {summary['n_sites']} sites. Use Python for the full model."
                )
            if "binding_site" in summary:
                sites.append(self._binding_site_summary(summary["binding_site"]))
            state = {
                "sites": "\n".join(sites) if sites else "No interaction sites.",
                "inspected_model": model_id,
                "site_count": summary["n_sites"],
                "site_rows": [
                    {
                        "index": index,
                        "features": site["features"],
                        "shape": site["shape"],
                    }
                    for index, site in enumerate(summary["sites"][:30])
                ],
            }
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
        elif action == "compare_saved":
            self._release_compared_pose(view, getattr(self, "_compared_run", None))
            self._compared_run = None
            recipe, report = self._compare_saved(workspace, values)
            sources = {
                role: {"attachment": values[role + "_id"], "run": ref}
                for role, ref in recipe["runs"].items()
            }
            self._compared_run, samples = self._compared_samples(report, sources)
            state = {
                "saved_comparison_request": values.get("saved_comparison_request"),
                "saved_comparison": self._comparison_presentation(report),
                "saved_comparison_recipe": json.dumps(
                    recipe, indent=2, ensure_ascii=False, allow_nan=False
                )
                + "\n",
                "saved_comparison_samples": samples,
            }
        elif action in _COMPARED_WORK_ACTIONS:
            state = self._compared_work_action(view, workspace, action, values)
        elif action in _SAVED_WORK_ACTIONS:
            state = self._saved_work_action(view, workspace, action, values)
        elif action in _RECIPE_ACTIONS:
            state = self._recipe_action(view, workspace, action, values)
        elif action == "prepare_trajectory_view":
            state = self._prepare_trajectory(
                view, workspace, values.get("trajectory_token")
            )
        elif action == "clear_frame_scores":
            workspace.screening.clear_frame_scores()
        elif action == "review_validation":
            return self._review_validation(workspace, values)
        elif action == "run_validation":
            return self._run_validation(workspace, values)
        elif action in {"plot_retrospective_scores", "select_retrospective_ligand"}:
            state = self._retrospective_action(workspace, action, values)
        elif action in _LOO_ACTIONS:
            state = self._loo_action(view, workspace, action, values)
        elif action == "export_validation_evidence":
            state = {
                "validation_file_request": values.get("validation_file_request"),
                "validation_file_status": "Validation evidence ready.",
                "validation_evidence_json": workspace.validation.export_panel_evidence(),
            }
        elif action == "open_validation_evidence":
            workspace.validation.open_panel_evidence(values.get("text"))
            state = {
                "validation_file_request": values.get("validation_file_request"),
                "validation_file_status": "Opened detached validation evidence.",
            }
        elif action in {
            "open_prepared",
            "review_prepared",
            "start_prepared",
            "stop_prepared",
            "prepared_status",
            "inspect_prepared",
            "export_prepared",
        }:
            return self._prepared_action(workspace, action, values)
        elif action in _MODEL_COMPARISON_ACTIONS:
            state = self._model_comparison_action(workspace, action, values)
        elif action in _PLACED_EVIDENCE_ACTIONS:
            state = self._pose_evidence_action(workspace, action, values)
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
                "result": f"Structure {report['structure_index']} · state {report['chemical_state_index']}"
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
        elif action in {"hide_overlay_site", "show_overlay_site"}:
            index = values.get("site_index")
            if type(index) is not int or index < 0:
                raise ValueError("Enter a nonnegative overlay site index.")
            workspace.scene.set_visible(
                self._selected(overlay), action == "show_overlay_site", site_index=index
            )
        elif action == "focus_overlay_site":
            index = values.get("site_index")
            workspace.scene.focus_site(self._selected(overlay), index)
            state = {"overlay_status": f"Focused site {index}."}
        elif action == "save_model":
            text = workspace.models.export_json(self._selected(model_id))
            if len(text.encode("utf-8")) > _NATIVE_JSON_BYTES:
                raise ValueError("Use Python to export this model.")
            state = {"download": text}
        elif action == "add_site":
            model_id = self._add_site(workspace, values)
            workspace.scene.show(model_id)
            state = self._shown(workspace, model_id)
        elif action == "place_site":
            self._place_site(workspace, values)
            state = {
                "placement_status": "Minimize the Add-ons card if it covers the canvas."
            }
        elif action == "edit_model":
            edit = {
                "name": values.get("name"),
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
            "review_consensus",
            "review_rigid_pose",
            "review_frame_scores",
        }:
            return self._review_source(workspace, action, values)
        elif action == "confirm_source":
            return self._confirm_source(workspace, values)
        elif action == "prepare_pose":
            return self._prepare_pose(view, workspace, values["pose"])
        else:
            return
        self._refresh_workspace(workspace, **{"message": "", **state})

    def _model_comparison_action(self, workspace, action, values):
        reply = {
            "model_comparison_request": values.get("model_comparison_request"),
            "model_comparison_status": "",
        }
        if action == "compare_models":
            if values.get("shared_frame") is not True:
                raise ValueError(
                    "Confirm that both models use the same coordinate system."
                )
            reference = self._selected(values.get("model_id"))
            candidate = self._selected(values.get("candidate"))
            tolerance = values.get("distance_tolerance", "").strip()
            options = {"distance_tolerance": tolerance} if tolerance else {}
            comparison = {
                "token": uuid4().hex,
                "reference_model_id": reference,
                "candidate_model_id": candidate,
                "report": workspace.models.compare(reference, candidate, **options),
            }
            reply["model_comparison_page"] = self._model_comparison_page(comparison)
            workspace._last_panel_model_comparison = comparison
            return reply

        comparison = workspace._last_panel_model_comparison
        if comparison is None or values.get("comparison_token") != comparison["token"]:
            raise ValueError(
                "This comparison is no longer current. Compare the models again."
            )
        if action == "page_model_comparison":
            reply["model_comparison_page"] = self._model_comparison_page(
                comparison, values.get("scope"), values.get("offset")
            )
            return reply

        role = values.get("role")
        report = comparison["report"]
        sizes = {"reference": report["n_sites"], "candidate": report["n_other_sites"]}
        if role not in sizes:
            raise ValueError("Choose the reference or candidate model.")
        overlay = comparison[f"{role}_model_id"]
        if action == "show_comparison_model":
            workspace.scene._show_registered_model(overlay)
            reply["model_comparison_status"] = f"Showing {role} model."
            return reply

        index = values.get("site_index")
        if type(index) is not int or not 0 <= index < sizes[role]:
            raise ValueError("Choose a site from the comparison.")
        if overlay not in workspace._overlays:
            raise ValueError(f"Show the {role} model before focusing its sites.")
        workspace.scene.focus_site(overlay, index)
        reply["model_comparison_status"] = f"Focused {role} site {index}."
        return reply

    @staticmethod
    def _model_comparison_page(comparison, scope="pairs", offset=0):
        report = comparison["report"]
        groups = {
            "pairs": report["matches"],
            "reference": report["unmatched_site_indices"],
            "candidate": report["unmatched_other_site_indices"],
        }
        if scope not in groups:
            raise ValueError("Choose matched pairs or unpaired sites.")
        group = groups[scope]
        selected, page = _evidence_window(group, offset)
        inputs = {
            "reference": report["inputs"]["pharmacophore"],
            "candidate": report["inputs"]["other"],
        }

        def site(role, index):
            return {
                "index": index,
                "features": inputs[role]["sites"][index]["features"],
            }

        if scope == "pairs":
            rows = [
                {
                    "reference": site("reference", pair["site_index"]),
                    "candidate": site("candidate", pair["other_site_index"]),
                    "distance_nm": _length_nm(pair["distance"]),
                }
                for pair in selected
            ]
        else:
            rows = [{scope: site(scope, index)} for index in selected]
        return {
            **page,
            "token": comparison["token"],
            "scope": scope,
            "rows": rows,
            "names": {
                role: item["name"] or "Untitled" for role, item in inputs.items()
            },
            "counts": {role: len(items) for role, items in groups.items()},
            "similarity": report["similarity"],
            "tolerance_nm": _length_nm(report["criteria"]["distance_tolerance"]),
        }

    @staticmethod
    def _pose_evidence_page(report, query, token, group="assignments", offset=0):
        if group not in _PLACED_EVIDENCE_FIELDS:
            raise ValueError("Choose an evidence group from the placed-pose report.")
        records, page = _evidence_window(report[_PLACED_EVIDENCE_FIELDS[group]], offset)
        rows = []
        for index, record in enumerate(records, offset):
            if group == "assignments":
                row = {
                    "site_index": record["site_index"],
                    "features": [record["feature"]],
                    "atom_indices": record["atom_indices"],
                    "distance_nm": _length_nm(record["distance"], field="distance"),
                }
            elif group == "missing":
                row = {
                    "site_index": record,
                    "features": query.interaction_sites[record].features,
                }
            else:
                row = {
                    "site_index": record["site_index"],
                    "features": ["excluded volume"],
                    "atom_indices": [record["atom_index"]],
                }
            rows.append({"evidence_index": index, **row})
        return {
            **page,
            "token": token,
            "structure_index": report["structure_index"],
            "group": group,
            "rows": rows,
            "counts": {
                key: len(report[field])
                for key, field in _PLACED_EVIDENCE_FIELDS.items()
            },
            "status": report["status"],
            "fit_value": report["fit_value"],
        }

    def _placed_evidence_page(self, workspace):
        evaluation = workspace._last_panel_evaluation
        return self._pose_evidence_page(
            evaluation["report"],
            workspace._model(evaluation["model_id"]),
            workspace._last_panel_evaluation_scope[0],
        )

    def _pose_evidence_action(self, workspace, action, values):
        prefix = "score" if values.get("evidence_source") == "score" else "placed"
        if prefix == "score":
            scores, row = workspace.screening._scored_structure()
            token = scores.evidence_token(row["structure_index"])
            identity, report = scores.source_identity, row["report"]
            query, model_id = scores.query, scores.model_id
            stale_message = (
                "Inspect the currently displayed structure before choosing evidence."
            )
        else:
            scope = workspace._last_panel_evaluation_scope
            stale_message = (
                "Inspect the latest placed evaluation before choosing evidence."
            )
            if scope is None:
                raise ValueError(stale_message)
            token, identity = scope
            evaluation = workspace._last_panel_evaluation
            report, model_id = evaluation["report"], evaluation["model_id"]
            query = workspace._model(model_id)
        if values.get("placed_token") != token:
            raise ValueError(stale_message)
        status_key = f"{prefix}_status"
        state = {
            f"{prefix}_token": token,
            f"{prefix}_request": values.get("placed_request"),
            status_key: "",
        }
        group, index = values.get("group"), values.get("evidence_index")
        if action == "page_placed_evidence":
            state[f"{prefix}_page"] = self._pose_evidence_page(
                report, query, token, group, values.get("offset")
            )
        elif action == "select_placed_atoms":
            atoms = workspace.screening._select_pose_evidence_atoms(
                report, identity, group, index
            )
            noun = "atom" if len(atoms) == 1 else "atoms"
            state[status_key] = f"Selected {len(atoms)} ligand {noun}."
        else:
            workspace.screening._pose_evidence_view(report, identity)
            if action == "show_placed_query":
                if prefix == "score" and model_id is None:
                    model_id = workspace.models.add(query)
                    scores.model_id = model_id
                workspace.scene._show_registered_model(model_id)
                state[status_key] = "Showing the evaluated query."
            else:
                row = workspace.screening._placed_row(report, group, index)
                site = row if group == "missing" else row["site_index"]
                if model_id not in workspace._overlays:
                    raise ValueError(
                        "Show the evaluated query before focusing its sites."
                    )
                workspace.scene.focus_site(model_id, site)
                state[status_key] = f"Focused query site {site}."
        return state

    def _saved_work_action(self, view, workspace, action, values):
        screen = workspace.screening
        attachment = values.get("run_id")
        if action == "plot_saved_work":
            screen.plot_saved_work(
                attachment,
                score_method=values.get("score_method"),
                pose=values.get("pose"),
                max_run_bytes=_COMPARISON_RUN_BYTES,
            )
            return {
                "saved_work_request": values.get("saved_work_request"),
                "rank_plot_status": "Score chart opened on the source canvas.",
            }
        if action in {"page_saved_work", "rank_saved_work"}:
            self._saved_ranking = None
        expected_run = None
        if action == "inspect_ranked_work":
            ranking = getattr(self, "_saved_ranking", None)
            work_key = values.get("work_key")
            if (
                ranking is None
                or ranking["attachment_id"] != attachment
                or ranking["token"] != values.get("ranking_token")
                or not isinstance(work_key, str)
                or work_key not in ranking["work_keys"]
            ):
                raise ValueError("Choose a result from the current score chart.")
            expected_run = ranking["run"]
        saved = screen._saved_run(attachment)
        if Path(saved["path"]).stat().st_size > _COMPARISON_RUN_BYTES:
            raise ValueError("Use Python for saved screening runs larger than 8 MiB.")
        state = {"saved_work_request": values.get("saved_work_request")}
        key = (attachment, values.get("work_key"))
        if action == "prepare_saved_pose":
            inspection = getattr(self, "_saved_inspection", None)
            if inspection is None or key != self._saved_inspection_key:
                raise ValueError(
                    "Inspect this saved work item before opening its views."
                )
            label = _saved_pose_label(inspection)
            self._prepare_pose_handle(
                view,
                workspace,
                inspection,
                self._saved_pose_handles,
                values.get("pose"),
                title=f"{label} · {values.get('pose')}",
            )
            state["saved_pose_views"] = self._pose_view_state(
                view, inspection, self._saved_pose_handles, label
            )
            recipe = self._saved_recipe
            state["saved_work_recipe"] = {
                **recipe,
                "options": {**recipe["options"], "pose": values["pose"]},
            }
            return state
        if action == "page_saved_work":
            self._release_saved_poses(view)
            state["saved_work_recipe"], state["saved_work_page"] = (
                workspace.recipes.capture_saved(
                    attachment,
                    "page",
                    max_run_bytes=_COMPARISON_RUN_BYTES,
                    options={
                        "offset": values.get("offset", 0),
                        "limit": _SAVED_WORK_PAGE_SIZE,
                        "status": values.get("status"),
                        "source_key": values.get("source_key"),
                    },
                )
            )
            state["saved_work_detail"] = ""
            return state
        if action == "rank_saved_work":
            self._release_saved_poses(view)
            state["saved_work_recipe"], ranking = workspace.recipes.capture_saved(
                attachment,
                "rank",
                max_run_bytes=_COMPARISON_RUN_BYTES,
                options={
                    "score_method": values.get("score_method"),
                    "limit": _SAVED_WORK_PAGE_SIZE,
                },
            )
            token = uuid4().hex
            page = {**_ranking_presentation(ranking), "token": token}
            self._saved_ranking = {
                "attachment_id": attachment,
                "token": token,
                "work_keys": {row["work_key"] for row in page["records"]},
                "run": state["saved_work_recipe"]["runs"]["run"],
            }
            state["saved_work_ranking"] = page
            state["saved_work_detail"] = ""
            return state
        recipe, inspection = workspace.recipes._capture_saved(
            attachment,
            "poses",
            {"work_key": key[1]},
            _COMPARISON_RUN_BYTES,
            scalar_fallback=True,
            expected_run=expected_run,
        )
        self._release_saved_poses(view)
        state["saved_work_recipe"] = recipe
        if inspection["original"] is not None:
            self._saved_inspection = inspection
            self._saved_inspection_key = key
            self._saved_recipe = recipe
            state["saved_pose_views"] = self._pose_view_state(
                view,
                inspection,
                self._saved_pose_handles,
                _saved_pose_label(inspection),
            )
        state["saved_work_detail"] = "\n".join(self._saved_inspection_lines(inspection))
        return state

    @staticmethod
    def _work_detail_lines(report):
        work, attempts = report["work_item"], report["attempts"]
        lines = [
            f"Run {report['run_id']} · {work['work_key']}",
            f"Source {work['source_key']} · occurrence {work['occurrence_key']}",
            f"{report['status']} · {attempts['started']} started · {attempts['committed']} confirmed",
        ]
        outcome = report["outcome"]
        if outcome is not None:
            score = outcome["ranking_score"]
            lines.append(
                "Unscored"
                if score is None
                else f"Score {score:g} · {outcome['score_method']}"
            )
            native = outcome["native_result"]
            if error := native.get("error"):
                lines.append(str(error)[:400])
            elif score is not None and outcome["score_method"] == "seeded_hit@1":
                try:
                    lines.extend(_saved_seed_lines(native))
                except (KeyError, TypeError, ValueError, RecordError):
                    # Older or partial native payloads can still carry a valid scalar.
                    lines.append(
                        "Saved search details unavailable. Inspect the native JSONL."
                    )
        return lines

    def _saved_inspection_lines(self, inspection):
        return self._work_detail_lines(inspection["work"]) + [
            f"{pose.capitalize()} pose unavailable · {error[:400]}"
            for pose, error in inspection["pose_errors"].items()
        ]

    @staticmethod
    def _replay_action_state(values):
        state = {"replay_request": values.get("replay_request")}
        if "replay_rank_request" in values:
            state.update(
                replay_token=values.get("replay_token"),
                replay_rank_request=values["replay_rank_request"],
            )
        return state

    def _recipe_action(self, view, workspace, action, values):
        state = self._replay_action_state(values)
        if action == "replay_recipe":
            self._release_replay(view)
            self._discard_trajectory(view, slot="replay")
            text = values.get("text")
            if (
                not isinstance(text, str)
                or len(text.encode("utf-8")) > _NATIVE_JSON_BYTES
            ):
                raise ValueError(
                    f"Choose a recipe JSON file up to {_NATIVE_JSON_MIB} MiB."
                )
            replay = workspace.recipes._replay(
                text,
                values.get("base_dir") or ".",
                values.get("paths"),
                _COMPARISON_RUN_BYTES,
                source_recipes.PANEL_SOURCE_BYTES,
                panel=True,
            )
            state["replay_result"] = self._receive_replay(view, replay)
            return state
        stored = getattr(self, "_replayed", None)
        if stored is None or stored["token"] != values.get("replay_token"):
            raise ValueError("Replay the current recipe before showing its results.")
        ranking = stored["ranking"]
        if action == "inspect_replayed_ranked_work":
            self._inspect_replayed_ranked_work(view, workspace, stored, values, state)
            return state
        if action == "plot_replayed_ranking":
            if ranking is None:
                raise ValueError(
                    "Replay a saved ranking before opening its score chart."
                )
            pose = values.get("pose")
            stored["ranking_plot_id"] = workspace.recipes._plot_replayed_ranking(
                ranking["page"],
                ranking["source"],
                pose=pose,
                max_run_bytes=_COMPARISON_RUN_BYTES,
                plots=workspace.screening._result_plot_service(pose),
            )
            state["replay_rank_plot_status"] = (
                "Score chart opened on the source canvas."
            )
            return state
        if action == "prepare_replayed_pose":
            inspection = stored["inspection"]
            if ranking is not None and (
                inspection is None
                or values.get("work_key")
                != stored["work_recipe"]["options"]["work_key"]
            ):
                raise ValueError(
                    "Inspect this replayed work item before opening its views."
                )
            if inspection is None:
                raise ValueError("This recipe has no pose to show.")
            label = (
                _saved_pose_label(inspection)
                if ranking is not None
                else "Replayed pharmacophore pose"
            )
            self._prepare_pose_handle(
                view,
                workspace,
                inspection,
                stored["handles"],
                values.get("pose"),
                title=f"{label} · {values.get('pose')}",
            )
            state["replay_pose_views"] = self._replayed_pose_views(view, stored)
            if ranking is not None:
                recipe = stored["work_recipe"]
                state["replay_rank_recipe"] = {
                    **recipe,
                    "options": {**recipe["options"], "pose": values["pose"]},
                }
            return state
        index = values.get("result_index")
        if type(index) is not int or not 0 <= index < len(stored["models"]):
            raise ValueError("Choose a replayed model to show.")
        if index not in stored["model_ids"]:
            stored["model_ids"][index] = workspace.models.add(stored["models"][index])
        revision = stored["model_ids"][index]
        workspace.scene.show(revision)
        return {
            **state,
            **self._shown(workspace, revision),
            "replay_status": "Replayed model added to this view.",
        }

    def _inspect_replayed_ranked_work(self, view, workspace, stored, values, state):
        ranking, work_key = stored["ranking"], values.get("work_key")
        if (
            ranking is None
            or not isinstance(work_key, str)
            or work_key not in ranking["work_keys"]
        ):
            raise ValueError("Choose a result from the current replayed score chart.")
        self._close_unpresented(view, stored["handles"])
        stored.update(inspection=None, work_recipe=None, handles={})
        recipe, inspection = workspace.recipes._capture_replayed_work(
            ranking["source"], work_key, _COMPARISON_RUN_BYTES
        )
        state["replay_rank_recipe"] = recipe
        state["replay_rank_detail"] = "\n".join(
            self._saved_inspection_lines(inspection)
        )
        if inspection["original"] is not None:
            stored.update(inspection=inspection, work_recipe=recipe)
            state["replay_pose_views"] = self._replayed_pose_views(view, stored)

    def _receive_replay(self, view, replay):
        lines = [
            f"{asset['role'].capitalize()} · {asset.get('file', 'retained snapshot')} · {asset['status']}"
            + (f" · {asset['detail'][:250]}" if "detail" in asset else "")
            for asset in replay["assets"]
        ]
        if replay["status"] != "replayed":
            return {"text": "\n".join(lines)}
        lines.append("Recipe replayed.")
        operation, result = replay["operation"], replay["result"]
        receipt = {}
        inspection, models = None, []
        compared_run, ranking = None, None
        if operation == "page":
            offset = result["offset"]
            lines.extend(
                f"{offset + index}. {row['work_key']} · {row['source_key']} · {row['occurrence_key']}"
                for index, row in enumerate(result["records"], 1)
            )
        elif operation == "rank":
            counts = result["summary"]["counts"]
            lines.append(
                f"{result['summary']['score_method']} · {counts['scored_work']} scored · {counts['failed_work']} failed · {counts['pending_work']} pending"
            )
            page = _ranking_presentation(result)
            ranking = {
                "source": replay["saved_sources"]["run"],
                "work_keys": {row["work_key"] for row in page["records"]},
                "page": page,
            }
            receipt["ranking"] = page
            receipt["can_plot_ranking"] = bool(page["records"]) and (
                getattr(view.addons.manager, "result_plots", None) is not None
            )
        elif operation == "inspect":
            lines.extend(self._work_detail_lines(result))
        elif operation == "compare":
            receipt["comparison"] = self._comparison_presentation(result)
            compared_run, receipt["comparison_samples"] = self._compared_samples(
                result, replay["saved_sources"]
            )
        elif operation in {"poses", "evaluate_poses"}:
            inspection = result
            if operation == "poses":
                lines.extend(self._work_detail_lines(result["work"]))
            else:
                lines.append(self._pose_report_text(result["report"]))
            for pose, detail in result["pose_errors"].items():
                lines.append(f"{pose.capitalize()} pose unavailable · {detail[:250]}")
        elif operation == "evaluate":
            lines.append(self._pose_report_text(result))
        elif operation == "score_frames":
            lines.extend(self._trajectory_lines(result["report"]))
            receipt["trajectory_view"] = self._retain_trajectory(view, result, "replay")
        else:
            models = result["models"] if isinstance(result, dict) else [result]
            lines.append(f"{len(models)} replayed models.")
        stored = {
            "token": uuid4().hex,
            "models": models,
            "model_ids": {},
            "handles": {},
            "inspection": inspection,
            "compared_run": compared_run,
            "ranking": ranking,
        }
        self._replayed = stored
        if inspection is not None:
            receipt["pose_views"] = self._replayed_pose_views(view, stored)
        if models:
            receipt["models"] = [
                {
                    "id": str(index),
                    "label": (
                        f"{model.name or 'Untitled'} · {model.n_interaction_sites} "
                        f"{'site' if model.n_interaction_sites == 1 else 'sites'}"
                    ),
                }
                for index, model in enumerate(models)
            ]
        return {**receipt, "text": "\n".join(lines), "token": stored["token"]}

    def _replayed_pose_views(self, view, stored):
        inspection = stored["inspection"]
        label = (
            _saved_pose_label(inspection) if "work" in inspection else "Replayed fit"
        )
        return {
            **self._pose_view_state(view, inspection, stored["handles"], label),
            "preferred": inspection.get("selected_pose"),
        }

    def _release_replay(self, view):
        stored = getattr(self, "_replayed", None)
        if stored is not None:
            self._close_unpresented(view, stored["handles"])
            self._release_compared_pose(view, stored.get("compared_run"))
            if card_id := stored.get("ranking_plot_id"):
                view.addons.manager.result_plots.close(card_id)
        self._replayed = None

    @staticmethod
    def _trajectory_lines(report):
        frames = report["frames"]
        scored = sum(row["score"] is not None for row in frames)
        lines = [
            f"{scored} of {len(frames)} structures scored · {report['score_method']}"
        ]
        lines.extend(
            f"Structure {row['structure_index']} · "
            + ("unscored" if row["score"] is None else f"coverage {row['score']:.6g}")
            for row in frames
        )
        if scored != len(frames):
            lines.append("Use the structure controls to inspect unscored structures.")
        if report["chemical_state"] != "reference":
            lines.append(
                "The independent structure view uses the reference chemical state."
            )
        return lines

    def _retain_trajectory(self, view, inspection, slot):
        self._discard_trajectory(view)
        self._retained_trajectory = {
            "slot": slot,
            "inspection": inspection,
            "token": uuid4().hex,
            "handles": {},
        }
        return self._trajectory_state(view)

    def _trajectory_state(self, view):
        record = self._retained_trajectory
        host = view.addons.manager.presentations
        return {
            "slot": record["slot"],
            "token": record["token"],
            "handle": record["handles"].get("trajectory"),
            "destinations": list(host.destinations),
        }

    def _prepare_trajectory(self, view, workspace, token):
        record = getattr(self, "_retained_trajectory", None)
        if record is None or token != record["token"]:
            raise ValueError(
                "Capture or replay the structure scores before preparing a view."
            )
        host = view.addons.manager.presentations
        if not host.destinations:
            raise RuntimeError("This host has no independent view destination.")
        live = {item["id"] for item in host.records()}
        if record["handles"].get("trajectory") not in live:
            record["handles"]["trajectory"] = workspace.scene.prepare_frame_scores(
                record["inspection"]
            )
        return {
            "trajectory_view": self._trajectory_state(view),
            "trajectory_token": token,
        }

    def _discard_trajectory(self, view, *, slot=None):
        record = getattr(self, "_retained_trajectory", None)
        if record is not None and (slot is None or record["slot"] == slot):
            self._close_unpresented(view, record["handles"])
            self._retained_trajectory = None

    def _project_action(self, workspace, action, values):
        view = workspace._view()
        self._discard_project_view(view)
        path = values.get("path")
        if not isinstance(path, str) or not path:
            raise ValueError("Enter the project manifest path on the Python host.")
        query_path, run_path = values.get("query_path"), values.get("run_path")
        options = dict(
            query_path=query_path,
            run_path=run_path,
            session_path=values.get("session_path"),
            max_query_bytes=_NATIVE_JSON_BYTES,
            max_run_bytes=_PROJECT_RUN_BYTES,
            max_session_bytes=_PROJECT_SESSION_BYTES,
        )
        if action == "save_project":
            if not query_path or not run_path:
                raise ValueError(
                    "Enter the native query and closed screening result paths."
                )
            manifest = workspace.project.save(
                path,
                session_has_overlay=options["session_path"] is not None
                and not values.get("show", True),
                session_overlay_id=values.get("session_overlay_id"),
                **options,
            )
            return {
                "project_status": f"Saved project for run {manifest['run']['run_id']}.",
                "project_view": None,
            }
        handle, report = workspace.project._open_panel(
            path, show=values.get("show", True), **options
        )
        state = {"project_status": self._project_status(report), "project_view": None}
        if handle is not None:
            self._project_handle = handle
            state["project_view"] = {
                "id": handle,
                "destinations": list(view.addons.manager.presentations.destinations),
            }
            state["project_status"] += "\nChoose where to show the verified project."
        elif report["status"] == "restored":
            state.update(
                selected=report["model_id"], selected_run=report["attachment_id"]
            )
        return state

    def _discard_project_view(self, view):
        handle = getattr(self, "_project_handle", None)
        if handle is not None:
            self._project_handle = None
            host = view.addons.manager.presentations
            if any(
                row["id"] == handle and row["destination"] is None
                for row in host.records()
            ):
                host.close(handle)

    @staticmethod
    def _project_status(report):
        if report["status"] == "restored":
            return f"Reopened the query and saved run {report['manifest']['run']['run_id']}."
        rows = ["Provide the original assets or exact copies, then reopen the project."]
        for asset in report["assets"]:
            line = f"{asset['role'].capitalize()} · {asset['file']} · {asset['status']}"
            if "detail" in asset:
                line += "\n" + asset["detail"][:260]
            rows.append(line)
        return "\n".join(rows)

    def _review_validation(self, workspace, values):
        self._validation_review = None
        kind = values.get("kind")
        actives, decoys = values.get("actives"), values.get("decoys")
        if not all(
            isinstance(group, list)
            and len(group) <= 8
            and all(isinstance(text, str) and 1 <= len(text) <= 256 for text in group)
            for group in (actives, decoys)
        ):
            raise ValueError(
                "Enter prepared ligand selections of up to 256 characters each."
            )
        model_id = None
        modeler_options = {}
        if kind == "retrospective":
            if not actives or not decoys or len(actives) + len(decoys) > 8:
                raise ValueError(
                    "Choose at least one active and one decoy, up to eight ligands in total."
                )
            model_id = self._selected(values.get("model_id"))
            query = workspace._model(model_id)
            method = f"Placed retrospective · {query.name or 'Selected model'} · checked pose coverage"
        elif kind == "loo":
            if decoys or not 3 <= len(actives) <= 5:
                raise ValueError(
                    "Choose three to five prepared active ligands for leave-one-out."
                )
            if values.get("aligned_frame") is not True:
                raise ValueError(
                    "Confirm that the active ligand coordinates are already aligned."
                )
            minimum = values.get("min_sites")
            if type(minimum) is not int or not 1 <= minimum <= 8:
                raise ValueError("Choose one to eight minimum consensus sites.")
            modeler_options = {**_LOO_OPTIONS, "n_points": minimum}
            method = (
                f"Leave one out · aligned clique consensus · at least {minimum} sites\n"
                "Evaluate the first hypothesis on each held-out pose."
            )
        else:
            raise ValueError("Choose retrospective or leave-one-out validation.")

        def resolve(source, selections, frame, state):
            atoms, frames = msm.get(source, n_atoms=True, n_structures=True)
            if atoms > 256 or frames > 64:
                raise ValueError(
                    "Use Python for systems larger than 256 atoms or 64 structures."
                )
            groups = _ligand_selections(source, selections, frame, state)
            if any(len(group) > 64 for group in groups):
                raise ValueError(
                    "Use Python for prepared ligands with more than 64 atoms."
                )
            return groups, frame

        groups, frame = workspace._read(
            resolve, None, actives + decoys, None, "reference"
        )
        token = uuid4().hex
        self._validation_review = (
            token,
            workspace._source_key(),
            kind,
            model_id,
            groups,
            frame,
            len(actives),
            modeler_options,
        )
        self._refresh_workspace(
            workspace,
            validation_request=values.get("validation_request"),
            validation_review=token,
            validation_plan=(
                f"{method}\nStructure {frame} · reference chemical state · "
                f"{len(actives)} active · {len(decoys)} decoy\n"
                + " · ".join(
                    f"Ligand {index}: {len(group)} atoms"
                    for index, group in enumerate(groups, 1)
                )
            ),
        )

    def _run_validation(self, workspace, values):
        review = getattr(self, "_validation_review", None)
        self._validation_review = None
        if (
            not review
            or review[0] != values.get("validation_review")
            or review[1] != workspace._source_key()
        ):
            raise ValueError(
                "Review the current cohort and structure before running validation."
            )
        _, _, kind, model_id, groups, frame, active_count, modeler_options = review
        if model_id is not None and model_id != values.get("model_id"):
            raise ValueError("Review validation for the currently selected query.")
        identity = workspace._frame_source_identity()
        prepared = workspace.validation.capture_ligands(groups, structure_index=frame)
        if kind == "retrospective":
            report = workspace.validation.retrospective(
                model_id,
                prepared[:active_count],
                prepared[active_count:],
                evaluator_factory=PoseEvaluator,
                on_error="record",
            )
        else:
            report = workspace.validation.leave_one_out(
                prepared,
                modeler_class=LigandBasedModeler,
                evaluator_factory=PoseEvaluator,
                modeler_kwargs=modeler_options,
            )
        workspace.validation._store_panel_validation(
            {
                "method": kind,
                "structure_index": frame,
                "chemical_state": "reference",
                "ligand_atom_indices": groups,
                "active_count": active_count,
                "modeler_kwargs": modeler_options,
                "report": report,
                "prepared": prepared,
                "query": None if model_id is None else workspace._model(model_id),
            },
            source_identity=identity,
            model_id=model_id,
        )
        self._release_loo_selection(workspace._view())
        self._refresh_workspace(
            workspace,
            validation_request=values.get("validation_request"),
            validation_plan="Validation complete.",
        )

    @staticmethod
    def _retrospective_action_state(values):
        return {
            "retrospective_token": values.get("retrospective_token"),
            "retrospective_plot_request": values.get("retrospective_plot_request"),
        }

    def _retrospective_action(self, workspace, action, values):
        state = self._retrospective_action_state(values)
        validation = workspace._last_panel_validation
        retained = workspace._last_panel_validation_scope
        if (
            validation is None
            or validation["method"] != "retrospective"
            or state["retrospective_token"] != retained["evidence"]["token"]
        ):
            raise ValueError("Choose a ligand from the latest retrospective cohort.")
        if action == "plot_retrospective_scores":
            workspace.validation.plot_last_retrospective_scores(
                threshold=values.get("threshold")
            )
            return {
                **state,
                "retrospective_plot_status": "Scores opened on the source canvas.",
            }
        atoms = workspace.validation.select_last_retrospective_ligand(
            values.get("input_index")
        )
        return {**state, "retrospective_status": f"Selected {len(atoms)} ligand atoms."}

    @staticmethod
    def _loo_action_state(action, values):
        if action == "page_loo_evidence":
            return {
                "loo_token": values.get("placed_token"),
                "loo_request": values.get("placed_request"),
            }
        if action == "plot_loo_rounds":
            return {
                "loo_run_token": values.get("loo_run_token"),
                "loo_plot_request": values.get("loo_plot_request"),
            }
        return {
            "loo_run_token": values.get("loo_run_token"),
            "loo_round_request": values.get("loo_round_request"),
        }

    def _loo_action(self, view, workspace, action, values):
        _, scope = workspace.validation._panel_cohort("loo")
        run_token = scope["evidence"]["token"]
        state = self._loo_action_state(action, values)
        selected = getattr(self, "_loo_selection", None)
        if action == "page_loo_evidence":
            if (
                selected is None
                or selected["run_token"] != run_token
                or selected["token"] != state["loo_token"]
            ):
                raise ValueError(
                    "Inspect a round from the latest leave-one-out report."
                )
            inspection = selected["inspection"]
            if inspection is None:
                raise ValueError("This round has no evaluated pose evidence.")
            return {
                **state,
                "loo_status": "",
                "loo_page": self._pose_evidence_page(
                    inspection["report"],
                    inspection["query"],
                    selected["token"],
                    values.get("group"),
                    values.get("offset"),
                ),
            }
        if values.get("loo_run_token") != run_token:
            raise ValueError("Inspect a round from the latest leave-one-out report.")
        if action == "plot_loo_rounds":
            workspace.validation.plot_last_leave_one_out_rounds()
            return {
                **state,
                "loo_plot_status": "Round fits opened on the source canvas.",
            }
        index = values.get("input_index")
        if action == "inspect_loo_round":
            self._release_loo_selection(view)
            return {
                **state,
                **self._inspect_loo_round(view, workspace, run_token, index),
            }
        if (
            selected is None
            or selected["run_token"] != run_token
            or type(index) is not int
            or selected["input_index"] != index
        ):
            raise ValueError("Inspect the selected held-out ligand first.")
        if action == "select_loo_ligand":
            atoms = workspace.validation.select_last_leave_one_out_ligand(index)
            return {
                **state,
                "loo_view_status": f"Selected {len(atoms)} held-out atoms.",
            }
        inspection, handles = selected["inspection"], selected["handles"]
        if inspection is None:
            raise ValueError("This round has no evaluated pose to show.")
        self._prepare_pose_handle(
            view,
            workspace,
            inspection,
            handles,
            values.get("pose"),
            title=selected["label"],
        )
        return {
            **state,
            "loo_pose_views": self._pose_view_state(
                view, inspection, handles, selected["label"]
            ),
        }

    def _inspect_loo_round(self, view, workspace, run_token, index):
        result = workspace.validation.inspect_last_leave_one_out_round(index)
        inspection = result["inspection"]
        label = _loo_round_label(index, result["structure_index"])
        token = uuid4().hex
        handles = {}
        self._loo_selection = {
            "run_token": run_token,
            "token": token,
            "input_index": index,
            "inspection": inspection,
            "handles": handles,
            "label": label,
        }
        training = ", ".join(str(index + 1) for index in result["training_indices"])
        atoms = ", ".join(map(str, result["held_out_atom_indices"]))
        lines = [
            label,
            f"Training ligands {training}",
            f"Held-out source atoms {atoms}",
        ]
        state = {"loo_page": None, "loo_pose_views": None}
        if inspection is None:
            lines.append("No hypothesis was returned for this training set.")
        else:
            query = inspection["query"]
            lines.append(f"First native hypothesis · {query.n_interaction_sites} sites")
            lines.extend(
                f"{pose.capitalize()} pose unavailable · {reason[:400]}"
                for pose, reason in inspection["pose_errors"].items()
            )
            state["loo_page"] = self._pose_evidence_page(
                inspection["report"], query, token
            )
            state["loo_pose_views"] = self._pose_view_state(
                view, inspection, handles, label
            )
        return {**state, "loo_round_detail": "\n".join(lines)}

    def _release_loo_selection(self, view):
        selected = getattr(self, "_loo_selection", None)
        if selected is not None:
            self._close_unpresented(view, selected["handles"])
        self._loo_selection = None

    @staticmethod
    def _compare_saved(workspace, values):
        screen = workspace.screening
        text = values.get("cohort_text")
        if (
            not isinstance(text, str)
            or len(text.encode("utf-8")) > _COMPARISON_INPUT_BYTES
        ):
            raise ValueError(
                "Choose a JSON file up to 256 KiB, or compare from Python."
            )
        document = json.loads(text)
        required = {"cohort", "baseline", "comparison"}
        options = {"ef_fractions", "bedroc_alpha"}
        if (
            not isinstance(document, dict)
            or not required <= document.keys() <= required | options
        ):
            raise ValueError("Supply cohort, baseline and comparison in the JSON file.")
        cohort = document["cohort"]
        if not isinstance(cohort, list) or len(cohort) > _COMPARISON_ITEMS:
            raise ValueError(
                "Supply up to 256 labelled cohort entries here, or compare from Python."
            )
        fractions = document.get("ef_fractions", ())
        if not isinstance(fractions, (list, tuple)) or len(fractions) > 10:
            raise ValueError(
                "Supply up to ten enrichment fractions here, or compare from Python."
            )

        arms = []
        for name in ("baseline", "comparison"):
            fields = document[name]
            if (
                not isinstance(fields, dict)
                or "input_mapping" not in fields
                or fields.keys() - {"input_mapping", "unscored", "source_metadata"}
            ):
                raise ValueError(
                    f"Supply the explicit work mapping for the {name} arm."
                )
            attachment = values.get(name + "_id")
            saved = screen._saved_run(attachment)
            if (
                saved["progress"]["counts"]["declared_work"] > _COMPARISON_ITEMS
                or Path(saved["path"]).stat().st_size > _COMPARISON_RUN_BYTES
            ):
                raise ValueError(
                    "This panel compares up to 256 work items and 8 MiB per run. Use Python for larger runs."
                )
            arms.append(
                dict(
                    fields,
                    attachment_id=attachment,
                    score_method=values.get("score_method"),
                )
            )
        recipe, report = workspace.recipes.capture_comparison(
            cohort,
            *arms,
            max_run_bytes=_COMPARISON_RUN_BYTES,
            **{key: document[key] for key in options if key in document},
        )
        return recipe, report

    def _compared_samples(self, report, sources):
        token = uuid4().hex
        arms = {
            role: {
                **source,
                "records": {
                    str(row["input_index"]): row
                    for row in report["arms"][role]["records"]
                },
            }
            for role, source in sources.items()
        }
        rows = [
            {
                "input_index": index,
                "label": baseline["label"],
                "baseline": self._compared_sample_status(baseline),
                "comparison": self._compared_sample_status(
                    arms["comparison"]["records"][index]
                ),
            }
            for index, baseline in arms["baseline"]["records"].items()
        ]
        return {"token": token, "arms": arms}, {"token": token, "rows": rows}

    @staticmethod
    def _compared_sample_status(record):
        outcome = record["outcome"]
        if outcome is not None:
            status = outcome["native_result"]["status"].replace("_", " ").capitalize()
        else:
            status = (
                "Pending" if record["work_item"] is not None else "Unavailable upstream"
            )
        return {"status": status, "score": record["score"]}

    def _compared_work_action(self, view, workspace, action, values):
        token = values.get("compared_token")
        scopes = (
            getattr(self, "_compared_run", None),
            (getattr(self, "_replayed", None) or {}).get("compared_run"),
        )
        scope = next(
            (entry for entry in scopes if entry and entry["token"] == token), None
        )
        if scope is None:
            raise ValueError("Choose a sample from the current comparison.")
        role, index = values.get("arm"), values.get("input_index")
        if role not in ("baseline", "comparison") or not isinstance(index, str):
            raise ValueError("Choose a sample and side from the comparison.")
        arm = scope["arms"][role]
        if index not in arm["records"]:
            raise ValueError("Choose an original input from the comparison.")
        key = (token, role, index)
        state = {
            "compared_token": token,
            "compared_work_request": values.get("compared_work_request"),
        }
        heading = f"{role.capitalize()} · input {index}"
        if action == "prepare_compared_pose":
            stored = scope.get("inspection")
            if stored is None or stored["key"] != key:
                raise ValueError("Inspect this sample on the selected side first.")
            inspection, handles = stored["inspection"], stored["handles"]
            pose = values.get("pose")
            self._prepare_pose_handle(
                view,
                workspace,
                inspection,
                handles,
                pose,
                title=f"{heading} · {_saved_pose_label(inspection)} · {pose}",
            )
            state["compared_pose_views"] = self._pose_view_state(
                view, inspection, handles, heading
            )
            return state

        self._release_compared_pose(view, scope)
        record = arm["records"][index]
        work = record["work_item"]
        lines = [heading]
        if work is None:
            cause = record["unscored_cause"]
            lines.append(f"Unavailable upstream · {cause['stage']} · {cause['reason']}")
        else:
            if "path" in arm:
                _, inspection = workspace.recipes._capture_replayed_work(
                    arm, work["work_key"], _COMPARISON_RUN_BYTES
                )
            else:
                _, inspection = workspace.recipes._capture_saved(
                    arm["attachment"],
                    "poses",
                    {"work_key": work["work_key"]},
                    _COMPARISON_RUN_BYTES,
                    scalar_fallback=True,
                    expected_run=arm["run"],
                )
            lines.extend(self._saved_inspection_lines(inspection))
            if inspection["original"] is not None:
                handles = {}
                scope["inspection"] = {
                    "key": key,
                    "inspection": inspection,
                    "handles": handles,
                }
                state["compared_pose_views"] = self._pose_view_state(
                    view, inspection, handles, heading
                )
        state["compared_work_detail"] = "\n".join(lines)
        return state

    @staticmethod
    def _comparison_presentation(report):
        coverage = [
            (label, report["arms"]["baseline"][key], report["arms"]["comparison"][key])
            for label, key in (
                ("Original cohort", "n_total"),
                ("Scored", "n_evaluated"),
                ("Pending", "n_pending_work"),
                ("Failed", "n_native_failed"),
                ("Unavailable upstream", "n_upstream_unscored"),
            )
        ]
        common = report["common_subset"]
        baseline, comparison = (
            common["metrics"][key] for key in ("baseline", "comparison")
        )

        def metric(value):
            return None if value is None else f"{value:.6g}"

        return {
            "criterion": report["score_method"],
            "paired": baseline["n_evaluated"],
            "actives": baseline["n_actives"],
            "inactives": baseline["n_inactives"],
            "coverage": coverage,
            "metrics": [
                (key, metric(baseline[key]), metric(comparison[key]), metric(delta))
                for key, delta in common["delta_comparison_minus_baseline"].items()
            ],
        }

    def _prepared_action(self, workspace, action, values):
        screening = workspace.screening
        run_id = values.get("prepared_id")
        extra = {}
        if action == "export_prepared":
            path = values.get("path")
            if not isinstance(path, str) or not path.strip():
                raise ValueError("Enter a new result file on the Python host.")
            receipt = screening.export_prepared(
                run_id, path, file_format=values.get("file_format", "jsonl")
            )
            self._refresh_workspace(
                workspace,
                prepared_export=canonical_json(receipt) + "\n",
                prepared_export_id=run_id,
                prepared_export_status=(
                    f"{receipt['exported_records']} confirmed outcomes exported · "
                    f"{receipt['pending_work']} pending\n{receipt['path']}"
                ),
            )
            return
        if action == "open_prepared":
            path = values.get("path")
            if not isinstance(path, str) or not path.strip():
                raise ValueError("Enter the prepared run folder on the Python host.")
            run_id = screening.attach_prepared(
                path, local_execution=values.get("local_execution", False)
            )
            self._prepared_review = None
            progress = screening.prepared_progress(run_id)
            extra.update(
                selected_prepared=run_id,
                prepared_open_status=f"Reopened run {run_id}.",
            )
        elif action == "review_prepared":
            plan = screening.review_prepared(run_id)
            recipe = plan["context"]["execution"]
            options = recipe["constructor_options"]
            settings = recipe["evaluation_options"]
            declaration = plan["context"]["compatibility"]["prepared_snapshot"]
            if isinstance(declaration, dict) and "provider" in declaration:
                declaration = declaration["provider"]
            limit = plan["limits"]
            items = plan["work_items"]
            preview = "\n".join(row["work_key"] for row in items[:6])
            if len(items) > 6:
                preview += f"\n… {len(items) - 6} additional work items"
            extra["prepared_plan"] = (
                f"{plan['name']} · {plan['work_count']} declared work items\n"
                f"{recipe['screening_method']} · {recipe['score_method']} · errors {recipe['on_error']}\n"
                f"Prepared snapshot {str(declaration)[:300]}\n"
                f"Query SHA-256 {plan['query']['sha256']}\n"
                f"Work manifest SHA-256 {plan['manifest_sha256']}\n"
                f"Evaluator {str(options)[:450]}\n"
                f"Input options {str(settings)[:450]}\n"
                f"{preview}\n"
                f"Results {plan['destination']}\n"
            )
            progress = screening.prepared_progress(run_id)
            if (
                plan["local_execution"]
                and not progress["active"]
                and progress["phase"] != "complete"
            ):
                token = uuid4().hex
                self._prepared_review = (run_id, token)
                extra["prepared_review"] = token
                extra["prepared_plan"] += (
                    f"One CPU and numerical thread · {limit['memory_mib']} MiB address-space limit"
                    f" · {limit['cpu_seconds']} CPU seconds · {limit['wall_seconds']} wall seconds"
                    f" · {limit['file_mib']} MiB per worker file"
                )
            else:
                self._prepared_review = None
                if not plan["local_execution"]:
                    extra["prepared_plan"] += (
                        "Review only. This plan needs an authorized execution route."
                    )
        elif action == "start_prepared":
            review = getattr(self, "_prepared_review", None)
            self._prepared_review = None
            if not review or review != (run_id, values.get("prepared_review")):
                raise ValueError("Review the prepared run before starting or resuming.")
            progress = screening.start_prepared(
                run_id,
                max_confirmations=values.get("max_confirmations"),
            )
        elif action == "stop_prepared":
            progress = screening.stop_prepared(run_id)
        else:
            progress = screening.prepared_progress(run_id)
        summary = progress["confirmed"]
        if action == "inspect_prepared":
            saved = screening.inspect_prepared(run_id)
            summary = saved["progress"]["counts"]
            extra["selected_run"] = saved["attachment_id"]
            extra["prepared_plan"] = "\n".join(
                [
                    f"Saved run {saved['progress']['run_id']}",
                    "First confirmed outcomes in manifest order",
                    *(
                        f"{row['work_key']} · {row['status']} · "
                        f"score {row['ranking_score'] if row['ranking_score'] is not None else 'unavailable'}"
                        for row in saved["first_outcomes"]
                    ),
                ]
            )
        rows = [progress["phase"].capitalize()]
        if summary is not None:
            rows.extend(
                (
                    f"{summary['committed_work']} of {summary['declared_work']} confirmed",
                    f"{summary['matched_work']} matched · {summary['not_matched_work']} not matched",
                    f"{summary['failed_work']} failed · {summary['pending_work']} pending",
                )
            )
        if progress["updated_at"]:
            rows.append(f"Worker update {progress['updated_at']}")
        if progress.get("message"):
            rows.append(progress["message"])
        self._refresh_workspace(
            workspace,
            prepared_state={
                key: progress[key] for key in ("run_id", "phase", "active", "saved")
            },
            prepared_text="\n".join(rows),
            message="",
            **extra,
        )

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
    def _site_inputs(cls, workspace, values, *, placing=False):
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
        if placing:
            if values["anchor"]:
                raise ValueError(
                    "Clear the molecular selection anchor to place on canvas."
                )
            if geometry == "cylinder":
                parameters["end"] = puw.quantity(cls._vector(values["end"]), unit)
        elif values["anchor"]:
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
        return {"name": values["name"], "model_id": model_id, **parameters}

    @classmethod
    def _add_site(cls, workspace, values):
        return workspace.models.add_site(
            values["geometry"],
            values["feature"],
            **cls._site_inputs(workspace, values),
        )

    def _place_site(self, workspace, values):
        def show_revision(revision):
            state = {"selected": revision, "placement_status": "Site added."}
            try:
                workspace.scene.show(revision)
                state.update(self._shown(workspace, revision))
            except Exception as exc:
                state["placement_status"] = f"Site added. Display failed: {exc}"[:1000]
            if self in workspace._panels:
                self._refresh_workspace(workspace, **state)

        workspace.models.place_site(
            values["geometry"],
            values["feature"],
            plane_point=puw.quantity(
                self._vector(values["plane_point"]), values["unit"]
            ),
            plane_normal=self._vector(values["plane_normal"]),
            canvas=values["canvas"],
            on_commit=show_revision,
            **self._site_inputs(workspace, values, placing=True),
        )

    @staticmethod
    def _binding_site_summary(report):
        association = report["association"]
        projection = association["region"]["projection"]
        source_atoms = list(
            dict.fromkeys(
                index
                for entry in projection["entries"]
                for index in entry["source_atom_indices"]
            )
        )
        recognition = association["recognition"]
        pairs = [entry["source_atom_indices"] for entry in recognition["retained"]]
        return "\n".join(
            [
                "Saved association verified. Current molecular applicability has not been assessed.",
                f"Original region atoms {source_atoms}",
                f"Recognition context atoms {recognition['evaluation']['selected_atom_indices']} on the target",
                f"Retained projection source atoms {pairs}",
            ]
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

    def _review_source(self, workspace, action, values):
        self._discard_trajectory(workspace._view(), slot="capture")
        model_id = values["model_id"]
        snapshot = values.get("source_snapshot")
        if snapshot is not None:
            if (
                not isinstance(snapshot, str)
                or not snapshot.strip()
                or Path(snapshot).suffix.lower() != ".h5msm"
            ):
                raise ValueError("Enter a new .h5msm path on the Python host.")
        if action in {"review_evaluate", "review_rigid_pose", "review_frame_scores"}:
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
        projection = {}
        if action == "review_consensus":
            selection, frame, projection = self._review_ligands(workspace, values)
        elif action == "review_frame_scores":

            def scope(source, atoms, frame, state):
                _, resolved, count = workspace.screening._frame_scope(
                    model_id, source, atoms, frame, state
                )
                return resolved, frame, {"frame_count": count}

            selection, frame, projection = workspace._read(
                scope, None, values["selection"], None, chemical_state
            )
        else:
            selection, frame = workspace._read(
                resolve, None, values["selection"], None, chemical_state
            )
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
        elif action == "review_rigid_pose":
            trials = values["max_trials"]
            if type(trials) is not int or not 1 <= trials <= 10_000:
                raise ValueError(
                    "Choose 1–10,000 trials in Studio or set a larger budget in Python."
                )
            projection = {
                "method": "rigid",
                "evaluator_options": {"max_trials": trials},
            }
            if values.get("conformer_frames"):
                frames = self._review_conformers(workspace, values["conformer_frames"])
                if trials * len(frames) > 10_000:
                    raise ValueError(
                        "Choose at most 10,000 total candidate trials in Studio."
                    )
                projection.update(
                    method="conformers",
                    evaluation_options={
                        "structure_indices": frames,
                        "on_error": "record",
                    },
                )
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
            snapshot,
        )
        result = f"Structure {frame} · chemical state {chemical_state}"
        if action == "review_consensus":
            details = " · ".join(
                f"ligand {index}: {len(atoms)} atoms"
                for index, atoms in enumerate(selection, 1)
            )
            method = projection["method"]
            settings = ", ".join(
                f"{key.replace('_', ' ')}: {value}"
                for key, value in projection["options"].items()
            )
            result += f"\n{_CONSENSUS_LABELS[method]} · {details}\n{settings}"
        else:
            indices = ", ".join(map(str, selection[:12]))
            suffix = ", …" if len(selection) > 12 else ""
            result += f" · {len(selection)} atoms ({indices}{suffix})"
        if action == "review_receptor":
            result += (
                f"\nDonor offsets {projection['donor_distances']} · "
                f"aromatic offsets {projection['aromatic_distances']} · "
                f"radius {projection['radius']} · budget {projection['max_hypotheses']}"
            )
        elif action == "review_complex":
            result += "\nStored analyses: " + ", ".join(projection["interaction_names"])
        elif action == "review_rigid_pose":
            if projection["method"] == "conformers":
                result += (
                    f"\nPrepared structures {frames} · up to {trials} candidate trials per structure"
                    "\nEach structure uses the displayed atom selection."
                )
            else:
                result += f"\nRigid fit · up to {trials} candidate trials · supplied pose checked separately"
        elif action == "review_frame_scores":
            result += f"\nChecked pose coverage for all {projection['frame_count']} loaded structures. The reviewed atom selection is fixed."
        if snapshot is not None:
            result += f"\nMolecular snapshot · {snapshot}"
        self._refresh_workspace(
            workspace,
            result=result,
            review=token,
            recipe="",
            review_request=values.get("review_request"),
        )

    @staticmethod
    def _review_ligands(workspace, values):
        selections = values["selections"]
        method = values["method"]
        support = values["min_support"]
        if not isinstance(selections, list) or not 2 <= len(selections) <= 8:
            raise ValueError(
                "Enter 2–8 prepared ligand selections or use Python for more."
            )
        if method not in source_recipes.CONSENSUS_LIMITS:
            raise ValueError("Choose a consensus method.")
        if method != "rigid" and values["aligned_frame"] is not True:
            raise ValueError("Confirm that the ligand coordinates are already aligned.")
        if type(support) is not int or not 2 <= support <= len(selections):
            raise ValueError(
                "Supporting ligands must be between two and the number of selections."
            )
        settings = {
            "min_support": support,
            "distance_tolerance": values["distance_tolerance"],
            **source_recipes.CONSENSUS_LIMITS[method],
        }
        groups, frame = workspace._read(
            lambda source, groups, frame, state: (
                _ligand_selections(source, groups, frame, state),
                frame,
            ),
            None,
            selections,
            None,
            values["chemical_state"],
        )
        return groups, frame, {"method": method, "options": settings}

    @staticmethod
    def _review_conformers(workspace, text):
        try:
            frames = [int(part) for part in text.split(",")]
        except (AttributeError, ValueError) as error:
            raise ValueError(
                "Enter comma-separated, zero-based structure indices."
            ) from error
        if not 1 <= len(frames) <= 8 or len(set(frames)) != len(frames):
            raise ValueError("Choose up to eight distinct prepared structures.")
        count = workspace._read(
            lambda source, *_: msm.get(source, n_structures=True),
            None,
            "all",
            None,
            "reference",
        )
        if any(frame < 0 or frame >= count for frame in frames):
            raise ValueError(f"Choose structure indices between 0 and {count - 1}.")
        return frames

    def _show_first_hypothesis(self, workspace, models, *, result, recipe, **state):
        revisions = workspace.models._add_many(models)
        self._refresh_workspace(
            workspace, result=result, review=None, recipe=recipe, **state
        )
        if revisions:
            workspace.scene.show(revisions[0])
            self._refresh_workspace(workspace, **self._shown(workspace, revisions[0]))

    @staticmethod
    def _query_recipe(query_json, statement):
        return (
            "# Use a view loaded with the original molecular system.\n"
            "from pharmacophoremt.io import from_json\n"
            "ph = view.addons.pharmacophoremt\n"
            f"query = from_json({query_json!r})\n"
            f"{statement}"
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
                "Review the current system, structure and selection before running."
            )
        (
            _,
            revision,
            action,
            model_id,
            selection,
            frame,
            chemical_state,
            projection,
            snapshot,
        ) = review
        if (
            action in {"review_evaluate", "review_rigid_pose", "review_frame_scores"}
            and values.get("model_id", model_id) != model_id
        ):
            raise ValueError("Review the currently selected query before running.")
        options = {
            "selection": selection,
            "structure_index": frame,
            "chemical_state": chemical_state,
        }
        state = {"source_recipe": None, "review_request": values.get("review_request")}

        def run(operation, *, with_query=False):
            if snapshot is not None:
                state["source_recipe"], result = source_recipes.capture(
                    workspace,
                    snapshot,
                    operation,
                    options,
                    model_id if with_query else None,
                    source_recipes.PANEL_SOURCE_BYTES,
                    panel=True,
                    expected_source=revision,
                )
                return result
            if with_query:
                return getattr(workspace.screening, operation)(model_id, **options)
            return getattr(workspace.modeler, operation)(**options)

        if action == "review_frame_scores":
            score_options = {"selection": selection, "chemical_state": chemical_state}
            if snapshot is None:
                report = workspace.screening.plot_frame_scores(
                    model_id, **score_options
                )
                scored = sum(row["score"] is not None for row in report["frames"])
                summary = f"{scored} of {len(report['frames'])} structures scored."
                if not report["plotted"]:
                    summary += (
                        " Use the structure controls to inspect unscored structures."
                    )
            else:
                options["score_method"] = "checked_pose_coverage@1"
                inspection = run("score_frames", with_query=True)
                summary = "\n".join(self._trajectory_lines(inspection["report"]))
                state["trajectory_view"] = self._retain_trajectory(
                    workspace._view(), inspection, "capture"
                )
            recipe = self._query_recipe(
                workspace.models.export_json(model_id),
                f"report = ph.screening.plot_frame_scores(query, **{score_options!r})",
            )
            self._refresh_workspace(
                workspace, result=summary, review=None, recipe=recipe, **state
            )
        elif action in {"review_build", "review_complex"}:
            operation = "from_complex" if action == "review_complex" else "from_ligand"
            options.update(projection)
            query = run(operation)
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
                **state,
            )
            workspace.scene.show(model_id)
            self._refresh_workspace(workspace, **self._shown(workspace, model_id))
        elif action == "review_receptor":
            options.update(projection)
            report = run("from_receptor")
            enumerated = report["report"]["enumeration"]
            result = (
                f"{len(report['models'])} hypotheses · {enumerated['total_possible']} possible · "
                f"{'complete' if report['complete'] else 'incomplete enumeration'}"
            )
            recipe = (
                "ph = view.addons.pharmacophoremt\n"
                f"report = ph.modeler.from_receptor(**{options!r})"
            )
            self._show_first_hypothesis(
                workspace, report["models"], result=result, recipe=recipe, **state
            )
        elif action == "review_consensus":
            options["selections"] = options.pop("selection")
            options.update(projection)
            report = run("from_ligands")
            models = [report] if projection["method"] == "aligned" else report["models"]
            recipe = (
                "ph = view.addons.pharmacophoremt\n"
                f"outcome = ph.modeler.from_ligands(**{options!r})"
            )
            label = _CONSENSUS_LABELS[projection["method"]]
            result = (
                f"{label} · {len(selection)} ligands · {len(models)} consensus models"
            )
            self._show_first_hypothesis(
                workspace, models, result=result, recipe=recipe, **state
            )
        elif action == "review_rigid_pose":
            options.update(projection)
            inspection = run("evaluate_poses", with_query=True)
            self._release_pose_views(workspace._view())
            workspace._last_studio_fit = inspection
            self._inspection = inspection
            report = inspection["report"]
            result = self._pose_report_text(report)
            if projection["method"] == "conformers":
                ensemble = report["ensemble"]
                best = report["best_conformer_index"]
                result += (
                    f"\n{ensemble['n_evaluated']} of {ensemble['n_requested']} structures evaluated"
                    f" · {ensemble['n_failed']} failed · "
                    + (
                        "pose unresolved"
                        if best is None
                        else f"selected structure {best}"
                    )
                )
                result += "\n" + "\n".join(
                    f"Structure {record['conformer_index']} · {record['status']} · fit {record['fit_value']}"
                    for record in report["conformers"]
                )
            else:
                result += (
                    f"\nRigid search: {report['search']['n_trials']} trials, "
                    f"{report['search']['n_fitted']} fittings"
                )
            if (
                inspection["original"] is not None
                and inspection["fitted"] is None
                and not inspection["pose_errors"]
            ):
                result += "\nThe selected result retained the original pose."
            for pose, message in inspection["pose_errors"].items():
                result += f"\nUnable to capture the {pose} view: {message[:200]}"
            recipe = self._query_recipe(
                workspace.models.export_json(model_id),
                f"inspection = ph.screening.evaluate_poses(query, **{options!r})",
            )
            self._refresh_workspace(
                workspace,
                result=result,
                review=None,
                recipe=recipe,
                pose_views=self._pose_views(workspace._view()),
                **state,
            )
        else:
            query_json = workspace.models.export_json(model_id)
            identity = workspace._frame_source_identity()
            report = run("evaluate", with_query=True)
            workspace._last_panel_evaluation = {
                "model_id": model_id,
                "model_name": workspace._model(model_id).name or "Unnamed query",
                "query_sha256": sha256(query_json.encode("utf-8")).hexdigest(),
                "report": report,
                "source_recipe": state["source_recipe"],
            }
            workspace._last_panel_evaluation_scope = (uuid4().hex, identity)
            state["placed_page"] = self._placed_evidence_page(workspace)
            recipe = self._query_recipe(
                query_json,
                f"report = ph.screening.evaluate(query, **{options!r})",
            )
            self._refresh_workspace(
                workspace,
                result=self._pose_report_text(report),
                review=None,
                recipe=recipe,
                pose_views=self._pose_views(workspace._view()),
                **state,
            )

    @staticmethod
    def _pose_report_text(report):
        outcome = f"{report['status']} · fit {report.get('fit_value')}"
        if "assignments" not in report:
            return outcome
        assignments = "\n".join(
            f"Site {entry['site_index']}: atoms {entry['atom_indices']}"
            for entry in report.get("assignments", [])[:20]
        )
        missing = report.get("missing_essential_sites", [])
        clashes = report.get("excluded_volume_clashes", [])
        return (
            f"{outcome}\n"
            f"Missing essential sites: {missing[:20]}\n"
            f"Exclusion clashes: {clashes[:20]}\n{assignments}"
        )

    def _send_frame_score(self, workspace):
        if workspace._frame_scores is not None:
            self.send(
                {
                    "type": "phmt-frame-score",
                    **self._structure_score_state(workspace),
                }
            )

    def _structure_score_state(self, workspace):
        state = {"frame_score": None, "score_page": None}
        scores = workspace._frame_scores
        if scores is None:
            return state
        if scores.source_identity != workspace._frame_source_identity():
            state["frame_score"] = (
                "These structure scores are historical. Review the current molecular system to calculate its scores."
            )
            return state
        index = workspace._view().current_structure_index
        analysis = scores.report
        if not 0 <= index < len(analysis["frames"]):
            state["frame_score"] = "This structure has no retained evidence."
            return state
        row = analysis["frames"][index]
        label = f"Structure {index} · {analysis['model_name']}"
        if row["score"] is None:
            error = row["report"]["error"]
            state["frame_score"] = (
                f"{label}\nUnscored · {error['stage']} · {error['message'][:200]}"
            )
            return state
        native = row["report"]
        state["frame_score"] = (
            f"{label} · coverage {row['score']:.6g}\n{self._pose_report_text(native)}"
        )
        state["score_page"] = self._pose_evidence_page(
            native, scores.query, scores.evidence_token(index)
        )
        return state

    def _pose_views(self, view):
        inspection = getattr(self, "_inspection", None)
        if inspection is None:
            return {"poses": [], "handles": {}, "destinations": []}
        report = inspection["report"]
        label = inspection["query"].name or "Unnamed query"
        return self._pose_view_state(
            view,
            inspection,
            getattr(self, "_pose_handles", {}),
            f"Last inspected fit · {label} · structure {report.get('structure_index')} · {report['status']}",
        )

    @staticmethod
    def _pose_view_state(view, inspection, handles, label):
        host = view.addons.manager.presentations
        live = {record["id"] for record in host.records()}
        return {
            "poses": [
                pose for pose in ("original", "fitted") if inspection[pose] is not None
            ],
            "handles": {
                pose: handle for pose, handle in handles.items() if handle in live
            },
            "destinations": list(host.destinations),
            "label": label,
        }

    def _prepare_pose(self, view, workspace, pose):
        inspection = getattr(self, "_inspection", None)
        if inspection is None:
            raise ValueError("Fit a pose before opening its views.")
        handles = getattr(self, "_pose_handles", {})
        self._prepare_pose_handle(view, workspace, inspection, handles, pose)
        self._pose_handles = handles
        self._refresh_workspace(
            workspace, pose_views=self._pose_views(view), message=""
        )

    @staticmethod
    def _prepare_pose_handle(view, workspace, inspection, handles, pose, *, title=None):
        host = view.addons.manager.presentations
        if not host.destinations:
            raise RuntimeError(
                "This MolSysViewer host has no independent view destination."
            )
        live = {record["id"] for record in host.records()}
        if handles.get(pose) not in live:
            handles[pose] = workspace.scene.prepare_pose(
                inspection, pose=pose, title=title
            )

    @staticmethod
    def _close_unpresented(view, handles):
        if handles:
            host = view.addons.manager.presentations
            unused = {
                record["id"]
                for record in host.records()
                if record["destination"] is None
            }
            for handle in unused.intersection(handles.values()):
                host.close(handle)

    def _release_pose_views(self, view):
        self._close_unpresented(view, getattr(self, "_pose_handles", {}))
        self._pose_handles = {}

    def _release_saved_poses(self, view):
        self._close_unpresented(view, getattr(self, "_saved_pose_handles", {}))
        self._saved_pose_handles = {}
        self._saved_inspection = None
        self._saved_inspection_key = None
        self._saved_recipe = None

    def _release_compared_pose(self, view, scope):
        if scope is not None and (stored := scope.pop("inspection", None)) is not None:
            self._close_unpresented(view, stored["handles"])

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


class PharmacophoreBuildPanel(PharmacophMTPharmacophorePanel):
    _esm = _ESM.replace("__PHARMT_PAGE__", "build")


class PharmacophoreEvaluatePanel(PharmacophMTPharmacophorePanel):
    _esm = _ESM.replace("__PHARMT_PAGE__", "evaluate")


class PharmacophoreScreeningPanel(PharmacophMTPharmacophorePanel):
    _esm = _ESM.replace("__PHARMT_PAGE__", "screening")


class PharmacophoreResultsPanel(PharmacophMTPharmacophorePanel):
    _esm = _ESM.replace("__PHARMT_PAGE__", "results")
