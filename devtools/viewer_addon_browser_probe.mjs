/** Opt-in PHMT scenario through real Jupyter widget comms; no test transport shim. */
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const base=process.env.PHMT_BROWSER_WORKSPACE;
const helper=process.env.PHMT_BROWSER_HELPER;
assert.ok(base && helper, 'Set PHMT_BROWSER_WORKSPACE and PHMT_BROWSER_HELPER');
const { chromium }=await import(pathToFileURL(helper).href);
const notebook=process.env.PHMT_BROWSER_NOTEBOOK || 'addon.ipynb';
assert.ok(/^[a-zA-Z0-9_-]+\.ipynb$/.test(notebook), 'Use a notebook basename');
const connection=JSON.parse(fs.readFileSync(base+'/connection.json','utf8'));
const browser=await chromium.launch();
const page=await browser.newPage({viewport:{width:1440,height:1050}});
const errors=[];
const pageErrorDetails=[];
const consoleMessages=[];
const results=[];
page.on('pageerror',e=>{errors.push(String(e));pageErrorDetails.push({message:String(e),stack:e.stack});});
page.on('console',m=>consoleMessages.push({type:m.type(),text:m.text().replace(/token=[A-Za-z0-9_-]+/g,'token=<redacted>')}));
let sequence=0;
async function cell(code, expression, timeout = 30000){
 const marker='PHMT_CONTROL_'+process.pid+'_'+(++sequence)+':';
 const editor=page.locator('.jp-Notebook .jp-CodeCell .cm-content').last();
 await editor.click();
 await editor.fill(code+`\nimport json\nprint('${marker}' + json.dumps(${expression}, default=str))`);
 await page.keyboard.press('Shift+Enter');
 const output=page.locator('.jp-OutputArea-output').filter({hasText:marker});
 await output.waitFor({timeout});
 const text=await output.innerText();
 return JSON.parse(text.split(marker).at(-1).split('\n')[0]);
}
async function downloadRecipe(button, filename){
 const pending = page.waitForEvent('download');
 await button.click();
 const download = await pending;
 await download.saveAs(base+'/notebooks/'+filename);
 return JSON.parse(fs.readFileSync(base+'/notebooks/'+filename,'utf8'));
}
const stateExpr="{'tags': view.shapes.tags(), 'owned': list(runtime.rendered_tags), 'events': list(runtime.event_log), 'records': view.shapes.records(), 'panel_mode': view.get_panel_mode_state()}";
async function toggle(){
 const close=page.getByTitle('Close (Esc)',{exact:true});
 if(await close.isVisible()) await close.click();
 else {
  // Current hosts auto-hide canvas controls and expose a keyboard-accessible hotspot.
  const hotspot=page.getByRole('button',{name:'Show canvas controls',exact:true});
  if(await hotspot.isVisible()) await hotspot.press('Enter');
  const mode=page.getByTitle('Panel mode (N / W)',{exact:true});
  await mode.waitFor({state:'visible'});
  await mode.press('Enter');
 }
}
async function remount(){
 await page.locator('[data-molsysviewer-addon-workspace-tab=core]:not([data-molsysviewer-result] *)').click();
 await page.locator('.pharmt-panel').waitFor({state:'detached'});
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]:not([data-molsysviewer-result] *)').click();
 await page.locator('.pharmt-panel').waitFor();
}
async function openTab(id, target=page){
 const pageName = id === 'pharmacophore' ? 'models' : id;
 const container = typeof target.page === 'function'
  ? target.locator('xpath=ancestor::*[descendant::*[@data-molsysviewer-addon-header-host]][1]')
  : target;
 const body = container.locator(`.pharmt-panel[data-pharmt-page="${pageName}"]`);
 if (!await body.isVisible()) {
  const tab = `[data-molsysviewer-addon-panel-tab="${id}"]`;
  await container.locator(container === target ? `${tab}:not([data-molsysviewer-result] *)` : tab).click();
 }
 await body.waitFor();
}
const taskPanels = {
 'Add a site':'pharmacophore', 'Compare models':'pharmacophore', 'Curate a variant':'pharmacophore',
 'Manage scene overlays':'pharmacophore', 'Site evidence and display settings':'pharmacophore',
 'Open a BindingSite association':'pharmacophore', 'Save and reopen a project':'pharmacophore',
 'Prepared library screening':'screening', 'Saved screening runs':'results',
 'Replay a recipe':'results', 'Validate prepared ligands':'results',
};
async function openTask(name, target=page){
 if (taskPanels[name]) await openTab(taskPanels[name], target);
 const summary = (typeof target.page === 'function' ? target : target.locator('.pharmt-panel')).getByText(name,{exact:true});
 if (!await summary.evaluate(node => node.closest('details').open)) await summary.click();
}
async function openSource(action, target=page){
 await openTab(['review_build','review_consensus','review_receptor','review_complex'].includes(action) ? 'build' : 'evaluate', target);
 await target.locator('#pharmt-source-method').selectOption(action);
}
async function chooseModel(id, target=page){
 const select = target.locator('#pharmt-model');
 if (await select.isVisible()) {
  await select.selectOption(id);
 } else {
  const row = target.locator(`[data-model-id="${id}"]`);
  if (await row.getAttribute('aria-expanded') !== 'true') await row.click();
 }
}
async function confirmReviewedAction(){
 const confirm = page.locator('[data-action="confirm_source"]');
 await page.waitForFunction(() => !document.querySelector('[data-action="confirm_source"]').disabled);
 await confirm.click();
}
async function clickPlotFrame(svg, sample){
 await svg.waitFor({state:'visible'});
 const point = await svg.evaluate((node,index) => {
  const coordinates = node.querySelector('polyline').getAttribute('points').trim().split(/\s+/)[index].split(',').map(Number);
  const location = node.createSVGPoint();
  [location.x, location.y] = coordinates;
  const screen = location.matrixTransform(node.getScreenCTM());
  const rect = node.getBoundingClientRect();
  return {x:screen.x - rect.left,y:screen.y - rect.top};
 }, sample);
 await svg.click({position:point});
}
async function inspectConsensusAndPoses(){
 await openSource('review_consensus');
 await page.locator('#pharmt-ligands').fill('atom_index < 8\natom_index >= 8 and atom_index < 16');
 await page.locator('#pharmt-aligned-frame').check();
 await page.locator('[data-action="review_consensus"]').click();
 await confirmReviewedAction();
 await page.waitForFunction(() => document.querySelector('#pharmt-result')?.textContent?.includes('1 consensus models'));
 const consensus=await cell('',"[model.n_interaction_sites for model in view.addons.pharmacophoremt._models.values()]");
 assert.ok(consensus.length===1 && consensus[0]>=3);
 results.push({control:'aligned consensus from two prepared selections',consensus});
 await openSource('review_rigid_pose');
 await page.locator('#pharmt-selection').fill('atom_index >= 16');
 await page.locator('#pharmt-conformer-frames').fill('0');
 await page.locator('[data-action="review_rigid_pose"]').click();
 await confirmReviewedAction();
 await page.waitForFunction(() => document.querySelector('#pharmt-result')?.textContent?.startsWith('matched · fit'));
 await page.locator('#pharmt-pose').selectOption('fitted');
 await page.locator('[data-action="prepare_pose"]').click();
 const open=page.getByRole('button',{name:'Show below the notebook cell',exact:true});
 await open.click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const result=await cell(
  'host = view.addons.manager.presentations\npose_id = host.records()[0]["id"]\npose_view = host.get(pose_id)',
  '[host.records()[0]["title"], pose_view.molsys.get_n_atoms(), len(pose_view.shapes.tags()), view.molsys.get_n_atoms()]',
 );
 assert.deepEqual(result.slice(0,2),['Fitted pharmacophore pose',8]);
 assert.ok(result[2]>=3);
 assert.equal(result[3],24);
 await page.locator('.jp-Notebook canvas').last().screenshot({path:base+'/fitted-pose.png'});
 results.push({control:'fitted pose and query in an independent notebook view',result});
 await remount();
 await openSource('review_rigid_pose');
 await page.locator('#pharmt-poses').waitFor({state:'visible'});
 assert.deepEqual(await cell('', '[record["state"] for record in host.records()]'), ['shown']);
 await cell('host.close(pose_id)', 'host.records()');
 await page.locator('#pharmt-pose').selectOption('original');
 await page.locator('[data-action="prepare_pose"]').click();
 await open.click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const original=await cell('', '[host.records()[0]["title"], host.get(host.records()[0]["id"]).molsys.get_n_atoms()]');
 assert.deepEqual(original,['Original pharmacophore pose',8]);
 results.push({control:'remounted Studio recovers the fit while the presented view survives',original});
}
const preparedCases = {
 prepared_run: { name:'Two prepared poses', method:'checked_pose_coverage', total:2, matched:1 },
 pubchem3d_pilot: { name:'PubChem3D pilot', method:'seeded_hit', total:3, matched:2, folder:'pubchem3d-screening',
  workKeys:['pubchem:1983:conformer:000007BF00000001:structure:0',
            'pubchem:2244:conformer:000008C400000001:structure:0',
            'pubchem:2519:conformer:000009D700000001:structure:0'] },
};
async function reopenPreparedInFreshView(folder, runId){
 assert.equal(await cell([
  'previous_view = view',
  'view.close()',
  'view = mv.View()',
  'view.addons.enable("pharmacophoremt")',
  'ph = view.addons.pharmacophoremt',
  'view.set_workspace_panel(workspace="pharmacophoremt", panel="pharmacophore")',
  'display(view)',
 ].join('\n'),'view is not previous_view and view.molsys is None'),true);
 await page.locator('canvas').last().waitFor({state:'visible'});
 await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await selectAddonOn(page);
 await openTask('Prepared library screening');
 const prepared = page.locator('#pharmt-prepared');
 assert.equal(await prepared.inputValue(),'');
 await page.getByText('Reopen a prepared run',{exact:true}).click();
 await page.getByLabel('Run folder on Python host',{exact:true}).fill(folder);
 await page.getByLabel('Allow the bounded local worker',{exact:true}).check();
 await page.getByRole('button',{name:'Reopen run',exact:true}).click();
 await page.locator('#pharmt-prepared-open-status').filter({hasText:runId}).waitFor();
 assert.equal(await prepared.inputValue(),runId);
}
async function checkCaffeineEdit(original){
 await openTab('pharmacophore');
 await page.locator('#pharmt-file').setInputFiles(original);
 const selected = page.locator('#pharmt-model option:checked');
 await selected.filter({hasText:'3 sites'}).waitFor({state:'attached'});
 await openTask('Curate a variant');
 await page.getByLabel('Variant name',{exact:true}).fill('Caffeine anchor');
 await page.locator('#pharmt-site-index').fill('0');
 await page.locator('#pharmt-edit-radius').fill('0.05');
 await page.getByRole('button',{name:'Create variant',exact:true}).click();
 await selected.filter({hasText:'Caffeine anchor'}).waitFor({state:'attached'});
 await openTask('Site evidence and display settings');
 const edited = await downloadRecipe(page.getByRole('button',{name:'Download JSON',exact:true}),'edited.json');
 assert.deepEqual(edited.interaction_sites.map(site => site.shape.radius),[0.05,0.15,0.15]);
 const actual = fs.readFileSync(base+'/notebooks/edited.json');
 const sha = createHash('sha256').update(actual).digest('hex');
 assert.equal(sha,await cell('', 'ph.screening.review_prepared(prepared_id)["query"]["sha256"]'));
 results.push({control:'the downloaded caffeine edit matches the query captured for screening',sha});
}

async function inspectPreparedRun(expected){
 if (expected.folder && process.env.PHMT_CAFFEINE_QUERY) {
  await checkCaffeineEdit(process.env.PHMT_CAFFEINE_QUERY);
 }
 const openPrepared = async () => {
  await openTask('Prepared library screening');
  await page.waitForFunction(name => document.querySelector('#pharmt-prepared option:checked')?.text === name, expected.name);
 };
 const progress = page.locator('#pharmt-prepared-progress');
 const start = page.locator('[data-action="start_prepared"]');
 await openPrepared();
 const runId = await page.locator('#pharmt-prepared').inputValue();
 await page.locator('[data-action="review_prepared"]').click();
 await page.waitForFunction(method => document.querySelector('#pharmt-prepared-plan')?.textContent?.includes(method), expected.method);
 const reviewed = await page.locator('#pharmt-prepared-plan').textContent();
 for (const key of expected.workKeys ?? []) assert.ok(reviewed.includes(key), key);
 await page.locator('#pharmt-prepared-limit').fill('1');
 await start.click();
 await page.waitForFunction(total => {
  const text = document.querySelector('#pharmt-prepared-progress')?.textContent;
  return text?.startsWith('Stopped') && text.includes(`1 of ${total} confirmed`);
 }, expected.total);
 results.push({control:'one confirmation survives a bounded pass',progress:await progress.innerText()});
 if (expected.folder) await reopenPreparedInFreshView(expected.folder, runId);
 else await remount();
 await openPrepared();
 await page.waitForFunction(total => document.querySelector('#pharmt-prepared-progress')?.textContent?.includes(`${total - 1} pending`), expected.total);
 await page.locator('[data-action="review_prepared"]').click();
 if (expected.folder) {
  const reopenedPlan = page.locator('#pharmt-prepared-plan').filter({hasText:'Work manifest SHA-256'});
  await reopenedPlan.waitFor();
  const originalHashes = reviewed.split('\n').filter(line=>line.includes('SHA-256'));
  assert.ok(originalHashes.length >= 2);
  for (const line of originalHashes) assert.ok((await reopenedPlan.textContent()).includes(line),line);
  results.push({control:'a fresh view reopened the same run and frozen plan with two items pending',runId});
 }
 await start.click();
 await page.waitForFunction(matched => {
  const text = document.querySelector('#pharmt-prepared-progress')?.textContent;
  return text?.startsWith('Complete') && text.includes(`${matched} matched · 1 not matched`);
 }, expected.matched);
 await page.locator('[data-action="inspect_prepared"]').click();
 await page.waitForFunction(() => document.querySelector('#pharmt-prepared-plan')?.textContent?.includes('not_matched · score 0'));
 const displayed = await page.locator('#pharmt-prepared-plan').textContent();
 for (const key of expected.workKeys ?? []) assert.ok(displayed.includes(key), key);
 const final = await cell('', 'ph.screening.prepared_progress(prepared_id)');
 assert.equal(final.confirmed.committed_work,expected.total);
 assert.equal(final.confirmed.pending_work,0);
 results.push({control:'resume and inspect positive and zero-score native outcomes',final});
 if (expected.folder) await inspectPubchem3dEvidence(expected, runId);
 await page.screenshot({path:base+'/prepared-screening.png'});
}

async function inspectPubchem3dEvidence(expected, runId){
 const [negative, hit, otherHit] = expected.workKeys;
 await page.getByText('Export confirmed results',{exact:true}).click();
 await page.getByLabel('New result file on Python host',{exact:true}).fill('panel.jsonl');
 await page.getByRole('button',{name:'Write results',exact:true}).click();
 const receipt = await downloadRecipe(page.getByRole('button',{name:'Download export receipt',exact:true}),'panel-receipt.json');
 const raw = fs.readFileSync(base+'/notebooks/panel.jsonl');
 assert.equal(receipt.configuration.run_id,runId);
 assert.equal(receipt.sha256,createHash('sha256').update(raw).digest('hex'));
 assert.equal(receipt.pending_work,0);
 const rows = raw.toString().trim().split('\n').map(line=>JSON.parse(line));
 assert.deepEqual(rows.map(row=>[row.work_key,row.occurrence_key,row.native_result.status,row.ranking_score,row.score_method]),[
  [negative,'selected:0','not_matched',0,'seeded_hit@1'],
  [hit,'selected:1','matched',1,'seeded_hit@1'],
  [otherHit,'selected:2','matched',1,'seeded_hit@1'],
 ]);

 await openTask('Saved screening runs');
 await page.locator('#pharmt-run').selectOption({label:expected.name});
 await page.getByText('Browse saved work items',{exact:true}).click();
 assert.equal(await page.locator('#pharmt-work-criterion').inputValue(),'seeded_hit@1');
 await page.getByRole('button',{name:'Rank observed scores',exact:true}).click();
 await page.locator('#pharmt-work-page').filter({hasText:'Showing 3 of 3 scored · seeded_hit@1'}).waitFor();
 await page.getByText('Inspect scores in a chart',{exact:true}).click();
 const chart = page.getByRole('list',{name:'Ranked saved scores'});
 const detail = page.locator('#pharmt-work-detail');
 await chart.getByRole('button',{name:`Rank 3, score 0, work item ${negative}, occurrence selected:0`}).click();
 await detail.filter({hasText:'No pose was fitted'}).waitFor();
 const rejection = await detail.innerText();
 assert.ok(rejection.includes('Score 0 · seeded_hit@1') && rejection.includes('0 fitted'));
 assert.ok(!rejection.includes('Assigned sites'));
 await detail.screenshot({path:base+'/saved-negative.png'});
 const rankedHit = chart.getByRole('button',{name:`Rank 1, score 1, work item ${hit}, occurrence selected:1`});
 await rankedHit.click();
 await page.locator('#pharmt-work-detail').filter({hasText:'occurrence selected:1'}).waitFor();
 assert.equal(await rankedHit.getAttribute('aria-current'),'true');
 const explanation = await detail.innerText();
 assert.ok(explanation.includes('Assigned sites 3') && explanation.includes('first match'));
 const anchor = rows[1].native_result.assignments.find(a => a.site_index === 0);
 assert.ok(explanation.includes(`Site 0 · hb acceptor · atoms [${anchor.atom_indices[0]}]`));
 assert.ok(!explanation.includes('No pose was fitted'));
 await detail.screenshot({path:base+'/saved-hit.png'});
 results.push({control:'saved work separates a zero without a fit from a hit with assigned atoms',rejection,explanation});
 const pose = page.locator('#pharmt-saved-poses');
 await pose.getByLabel('Saved pose',{exact:true}).selectOption('fitted');
 await pose.getByRole('button',{name:'Prepare saved pose view',exact:true}).click();
 await pose.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);

 const evidence = await cell([
  'from hashlib import sha256',
  'import molsysmt as msm',
  'import numpy as np',
  'from pharmacophoremt import pyunitwizard as puw',
  'from pharmacophoremt_results import canonical_json',
  'from pharmacophoremt.screening import LocalPreparedScreeningRun',
  'host = view.addons.manager.presentations',
  'record, = host.records()',
  'child = host.get(record["id"])',
  'actual = puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm")',
  'with LocalPreparedScreeningRun("pubchem3d-screening").open_results() as reader:',
  `    outcome = reader.work_item(${JSON.stringify(hit)})["outcome"]["native_result"]`,
  '    attempts = reader.progress()["attempts"]',
  '    native_export = reader.to_jsonl("direct-native.jsonl")',
  '    query_matches = reader.query_bytes == manifest.with_name("query.json").read_bytes()',
  '    manifest_sha = reader.configuration["context"]["compatibility"]["prepared_snapshot"]["manifest_sha256"]',
  '    manifest_matches = manifest_sha == sha256(manifest.read_bytes()).hexdigest()',
  'aligned = puw.QuantityRecord.from_dict(outcome["alignment"]["aligned_atom_coordinates"]).to_quantity(unit="nm")',
  'expected = puw.get_value(aligned, to_unit="nm")[:, np.argsort(outcome["selected_atom_indices"]), :]',
  'assert actual.shape == expected.shape == (1, 21, 3)',
  'maximum_error_nm = float(np.max(np.abs(actual - expected)))',
  'receipt = json.loads(Path("panel-receipt.json").read_bytes())',
  'configuration_sha = sha256(canonical_json(receipt["configuration"]).encode("utf-8")).hexdigest()',
 ].join('\n'),'dict(title=record["title"], destination=record["destination"], atoms=actual.shape[1], maximum_error_nm=maximum_error_nm, source_view_empty=view.molsys is None, attempts=attempts, native_sha=native_export["sha256"], configuration_sha=configuration_sha, query_matches=query_matches, manifest_matches=manifest_matches)');
 assert.equal(evidence.title,`${hit} · selected:1 · structure 0 · fitted`);
 assert.equal(evidence.destination,'notebook');
 assert.equal(evidence.source_view_empty,true);
 assert.ok(evidence.maximum_error_nm <= 1e-12);
 assert.equal(evidence.query_matches,true);
 assert.equal(evidence.manifest_matches,true);
 assert.deepEqual(evidence.attempts,{started:3,staged:3,committed:3});
 assert.equal(evidence.native_sha,receipt.sha256);
 assert.equal(evidence.configuration_sha,receipt.configuration_sha256);
 assert.deepEqual(fs.readFileSync(base+'/notebooks/direct-native.jsonl'),raw);
 results.push({control:'the selected PubChem3D hit opened its saved fitted coordinates and preserved the native export',...evidence});
}

async function inspectRecoverableScreening(){
 page.setDefaultTimeout(22000);
 const prepared = page.locator('#pharmt-prepared');
 const progress = page.locator('#pharmt-prepared-progress');
 const start = page.getByRole('button',{name:'Start or resume screening',exact:true});
 const stop = page.getByRole('button',{name:'Stop after current work',exact:true});
 const inspect = page.getByRole('button',{name:'Inspect saved progress',exact:true});
 const limit = page.getByLabel('Confirmations this pass',{exact:true});
 const exportSection = page.locator('#pharmt-prepared-export');
 const review = async () => {
  await openTask('Prepared library screening');
  await page.getByRole('button',{name:'Review plan',exact:true}).click();
  const received = page.locator('#pharmt-prepared-plan').filter({hasText:'Work manifest SHA-256'});
  await received.waitFor();
  return received.innerText();
 };
 const readExport = async (filename, expectedPending) => {
  await exportSection.waitFor();
  if (await exportSection.getAttribute('open') === null) {
   await page.getByText('Export confirmed results',{exact:true}).click();
  }
  await page.getByLabel('New result file on Python host',{exact:true}).fill(filename);
  await page.getByRole('button',{name:'Write results',exact:true}).click();
  const receipt = await downloadRecipe(page.getByRole('button',{name:'Download export receipt',exact:true}),filename+'.receipt.json');
  const raw = fs.readFileSync(base+'/notebooks/'+filename);
  assert.equal(receipt.configuration.run_id,runId);
  assert.equal(receipt.file_format,'jsonl');
  assert.equal(receipt.bytes,raw.length);
  assert.equal(receipt.sha256,createHash('sha256').update(raw).digest('hex'));
  assert.equal(receipt.pending_work,expectedPending);
  assert.equal(receipt.exported_records,4-expectedPending);
  return {receipt,rows:raw.toString().trim().split('\n').map(row=>JSON.parse(row))};
 };
 const openSavedWork = async () => {
  await openTask('Saved screening runs');
  await page.locator('#pharmt-run').selectOption({label:'Recoverable propane'});
  const browse = page.getByText('Browse saved work items',{exact:true});
  if (!await browse.evaluate(node=>node.closest('details').open)) await browse.click();
  await page.waitForFunction(() => document.querySelector('#pharmt-work-criterion')?.value === 'checked_pose_coverage@1');
 };

 await openTask('Prepared library screening');
 await prepared.locator('option:checked').filter({hasText:'Recoverable propane'}).waitFor({state:'attached'});
 const runId = await prepared.inputValue();
 const originalPlan = await review();
 await limit.fill('33');
 await start.click();
 const startStatus = page.locator('#pharmt-prepared-start-status');
 await startStatus.filter({hasText:'Confirm between 1 and 32'}).waitFor();
 assert.match(await startStatus.innerText(), /Review the plan again to retry/);
 await review();
 assert.equal(await startStatus.innerText(), '');
 results.push({control:'a refused start explains the limit in the task and a fresh review enables retry'});
 await limit.fill('2');
 await start.click();
 await progress.filter({hasText:'1 failed · 2 pending'}).waitFor();
 await inspect.waitFor();
 await page.waitForFunction(() => !document.querySelector('[data-action="inspect_prepared"]').disabled);
 await review();
 await limit.fill('');
 await start.click();
 await stop.click();
 await progress.filter({hasText:'Stopped at a confirmation boundary.'}).waitFor();
 await progress.filter({hasText:'2 of 4 confirmed'}).waitFor();
 await inspect.click();
 await page.locator('#pharmt-prepared-plan').filter({hasText:'work:missing-frame · failed · score unavailable'}).waitFor();
 const partial = await readExport('partial-confirmed.jsonl',2);
 assert.deepEqual(partial.rows.map(row=>[row.work_key,row.native_result.status,row.ranking_score]),[
  ['work:match','matched',1],['work:missing-frame','failed',null],
 ]);
 assert.equal(partial.rows[1].native_result.error.stage,'source');
 results.push({control:'the explicit stop preserved a confirmed match, a native failure and two pending work items', runId, pending:partial.receipt.pending_work});

 await reopenPreparedInFreshView('recoverable-prepared', runId);
 await progress.filter({hasText:'1 failed · 2 pending'}).waitFor();
 await inspect.click();
 await openSavedWork();
 assert.equal(await page.getByRole('button',{name:'Rank observed scores',exact:true}).isEnabled(),true);
 await page.locator('#pharmt-work-filter').selectOption('pending');
 await page.getByRole('button',{name:'Browse work',exact:true}).click();
 await page.locator('#pharmt-work-item option').filter({hasText:'work:displaced'}).waitFor({state:'attached'});
 const items = await page.locator('#pharmt-work-item option').allTextContents();
 assert.deepEqual(items.slice(1),[
  'work:displaced · analytical:propane · occurrence:displaced',
  'work:repeat-match · analytical:propane · occurrence:repeat-match',
 ]);

 const plan = await review();
 for (const line of originalPlan.split('\n').filter(line=>line.includes('SHA-256'))) assert.ok(plan.includes(line),line);
 await start.click();
 await progress.filter({hasText:'4 of 4 confirmed'}).waitFor();
 await progress.filter({hasText:'1 failed · 0 pending'}).waitFor();
 const final = await readExport('all-confirmed.jsonl',0);
 assert.deepEqual(final.receipt.configuration,partial.receipt.configuration);
 assert.deepEqual(final.rows.slice(0,2),partial.rows);
 assert.deepEqual(final.rows.slice(2).map(row=>[row.work_key,row.native_result.status,row.ranking_score]),[
  ['work:displaced','not_matched',0],['work:repeat-match','matched',1],
 ]);
 const native = await cell([
  'from hashlib import sha256',
  'from pathlib import Path',
  'from pharmacophoremt_results import ScreeningRunView, canonical_json',
  'def configuration_digest(filename):',
  '    receipt = json.loads(Path(filename).read_bytes())',
  '    return sha256(canonical_json(receipt["configuration"]).encode("utf-8")).hexdigest()',
  'with ScreeningRunView.open("recoverable-prepared/results.sqlite3") as reader:',
  '    counts = reader.progress()',
  '    export = reader.to_jsonl("direct-native.jsonl")',
 ].join('\n'),'[counts, export["sha256"], configuration_digest("partial-confirmed.jsonl.receipt.json"), configuration_digest("all-confirmed.jsonl.receipt.json")]');
 assert.deepEqual(native[0].attempts,{started:4,staged:4,committed:4});
 assert.equal(native[1],final.receipt.sha256);
 assert.deepEqual(native.slice(2), [partial.receipt.configuration_sha256,final.receipt.configuration_sha256]);
 assert.deepEqual(fs.readFileSync(base+'/notebooks/direct-native.jsonl'),fs.readFileSync(base+'/notebooks/all-confirmed.jsonl'));
 results.push({control:'a fresh view resumed only pending work and exported the same native evidence and bytes', counts:native[0].counts, attempts:native[0].attempts, sha256:native[1], configurationSha256:native.slice(2)});

 await inspect.click();
 await page.locator('#pharmt-prepared-plan').filter({hasText:'work:repeat-match · matched · score 1'}).waitFor();
 await openSavedWork();
 await page.getByRole('button',{name:'Rank observed scores',exact:true}).click();
 await page.locator('#pharmt-work-page').filter({hasText:'Showing 3 of 3 scored · checked_pose_coverage@1'}).waitFor();
 await page.getByText('Inspect scores in a chart',{exact:true}).click();
 const chart = page.getByRole('list',{name:'Ranked saved scores'});
 await chart.getByRole('button',{name:'Rank 3, score 0, work item work:displaced, occurrence occurrence:displaced'}).waitFor();
 const hit = chart.getByRole('button',{name:'Rank 2, score 1, work item work:repeat-match, occurrence occurrence:repeat-match'});
 await hit.click();
 await page.locator('#pharmt-work-detail').filter({hasText:'occurrence occurrence:repeat-match'}).waitFor();
 assert.equal(await hit.getAttribute('aria-current'),'true');
 const pose = page.locator('#pharmt-saved-poses');
 await pose.getByLabel('Saved pose',{exact:true}).selectOption('original');
 await pose.getByRole('button',{name:'Prepare saved pose view',exact:true}).click();
 await pose.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const opened = await cell([
  'host = view.addons.manager.presentations',
  'record, = host.records()',
  'child = host.get(record["id"])',
  'coords = puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[record["title"], record["destination"], coords.round(8).tolist(), view.molsys is None]');
 assert.deepEqual(opened,['work:repeat-match · occurrence:repeat-match · structure 1 · original','notebook',[[[0,0,0],[0.15,0,0],[0.3,0,0]]],true]);
 results.push({control:'the recovered ranking kept the saved criterion and opened the exact selected pose',opened});
 await page.screenshot({path:base+'/recoverable-screening.png'});
}

async function compareModels(){
 assert.equal(await cell('view.set_panel_mode("addons", expanded=True)', 'view.molsys is not None'),true);
 await selectAddonOn(page);
 const [reference,candidate,other] = await cell([
  'ph = view.addons.pharmacophoremt',
  'from pharmacophoremt import pyunitwizard as puw',
  'ids = []',
  'for name, shift, last in [("Reference", 0, 11), ("Candidate", 0.04, 12), ("Other revision", 0.2, 13)]:',
  '    comparison_model = Pharmacophore(name=name)',
  '    for x in [0, *(0.5 * index + shift for index in range(1, 21)), last]:',
  '        comparison_model.add_interaction_site(HydrophobicSphere(puw.quantity([x, 0, 0], "nm"), "0.2 nm"))',
  '    ids.append(ph.models.add(comparison_model))',
  'focus_requests = []',
  'send_to_view = view._send',
  'def capture_focus(message):',
  '    if message.get("op") == "zoom_to_position":',
  '        focus_requests.append(message["center"])',
  '    send_to_view(message)',
  'view._send = capture_focus',
 ].join('\n'), 'ids');
 await openTask('Compare models');
 const revisions = page.locator('#pharmt-model');
 await revisions.selectOption(reference);
 await page.getByLabel('Candidate',{exact:true}).selectOption(candidate);
 await page.getByLabel('Center distance tolerance',{exact:true}).fill('0.1 nm');
 await page.getByLabel('Both models use the same coordinate system',{exact:true}).check();
 await page.getByRole('button',{name:'Compare with selected model',exact:true}).click();
 const summary = page.locator('#pharmt-comparison');
 const range = page.locator('#pharmt-model-comparison-range');
 await summary.filter({hasText:'21 matched pairs'}).waitFor();
 await range.filter({hasText:'1–20 of 21'}).waitFor();
 await page.getByRole('button',{name:'Show candidate',exact:true}).click();
 await page.locator('#pharmt-model-comparison-status').filter({hasText:'Showing candidate model.'}).waitFor();
 await page.getByRole('button',{name:'Next sites',exact:true}).click();
 await range.filter({hasText:'21 of 21'}).waitFor();
 await revisions.selectOption(other);
 await page.getByRole('button',{name:'Focus candidate site 20',exact:true}).click();
 await page.locator('#pharmt-model-comparison-status').filter({hasText:'Focused candidate site 20.'}).waitFor();
 const evidence = await cell([
  'import asyncio, math',
  'async def focused_target():',
  '    for attempt in range(80):',
  '        target = (view.camera.get_snapshot() or {}).get("target", [])',
  '        if len(target) == 3 and all(math.isclose(a, b, abs_tol=0.05) for a, b in zip(target, [100.4, 0, 0])):',
  '            return target',
  '        await asyncio.sleep(0.1)',
  '    return target',
  'target = await focused_target()',
  'report = ph.models.last_panel_comparison()',
 ].join('\n'), '[target, focus_requests, report["reference_model_id"], report["candidate_model_id"], list(ph._overlays), view.shapes.contains("unrelated-control")]');
 const atSite = coordinates => coordinates?.length === 3 && coordinates.every((x,i)=>Math.abs(x-[100.4,0,0][i])<0.05);
 assert.ok(atSite(evidence[1].at(-1)), `Unexpected focus request: ${JSON.stringify(evidence[1])}`);
 assert.ok(atSite(evidence[0]), `Unexpected rendered camera target: ${evidence[0]}`);
 assert.deepEqual(evidence.slice(2),[reference,candidate,[candidate],true]);
 const groups = page.getByLabel('Comparison sites',{exact:true});
 await groups.focus();
 await groups.selectOption('reference');
 await page.getByRole('button',{name:'Focus reference site 21',exact:true}).waitFor();
 assert.equal(await groups.evaluate(element=>document.activeElement===element),true);
 await groups.selectOption('candidate');
 await page.getByRole('button',{name:'Focus candidate site 21',exact:true}).waitFor();
 results.push({control:'matched and unpaired site pages keep their native revisions after a different model is selected', target:evidence[0]});
}

async function compareSavedRuns(){
 await openTask('Saved screening runs');
 await page.getByText('Compare two saved runs',{exact:true}).click();
 await page.getByLabel('Baseline run',{exact:true}).selectOption({label:'Baseline control'});
 await page.getByLabel('Comparison run',{exact:true}).selectOption({label:'Comparison control'});
 await page.getByLabel('Score criterion',{exact:true}).selectOption('checked_pose_coverage');
 const upload = page.getByLabel('Cohort and work mappings (JSON)',{exact:true});
 const compare = page.getByRole('button',{name:'Compare saved runs',exact:true});
 const path = base+'/notebooks/comparison-cohort.json';
 const document = JSON.parse(fs.readFileSync(path,'utf8'));
 for (let index=100;index<116;index++) {
  document.cohort.push({input_index:index,label:index%2});
  for (const arm of ['baseline','comparison']) {
   document[arm].unscored.push({input_index:index,stage:'preparation',reason:'pagination control'});
  }
 }
 const largeIndex = '1152921504606846979';
 const text = JSON.stringify(document).replaceAll('"input_index":115,',`"input_index":${largeIndex},`);
 await upload.setInputFiles({name:'comparison-cohort.json',mimeType:'application/json',buffer:Buffer.from(text)});
 await compare.click();
 const coverage = page.getByRole('table',{name:'Cohort coverage'});
 const metrics = page.getByRole('table',{name:'Paired metrics'});
 const scored = coverage.getByRole('row',{name:'Scored 2 3',exact:true});
 await scored.waitFor();
 assert.deepEqual(await scored.getByRole('cell').allTextContents(), ['2','3']);
 await coverage.getByRole('row',{name:'Pending 1 0'}).waitFor();
 await coverage.getByRole('row',{name:'Failed 1 1'}).waitFor();
 await coverage.getByRole('row',{name:'Unavailable upstream 17 17'}).waitFor();
 await metrics.getByRole('row',{name:'AUC 1 0 -1'}).waitFor();
 const liveSamples = page.locator('#pharmt-compared-samples');
 await liveSamples.getByText('Inspect original samples',{exact:true}).click();
 const detail = page.locator('#pharmt-compared-detail');
 const baseline = liveSamples.getByRole('button',{name:'Inspect baseline evidence for input 0',exact:true});
 await baseline.click();
 await detail.filter({hasText:'Baseline · input 0'}).filter({hasText:'baseline:0'}).filter({hasText:'Score 1'}).waitFor();
 const comparison = liveSamples.getByRole('button',{name:'Inspect comparison evidence for input 0',exact:true});
 await comparison.press('Enter');
 await detail.filter({hasText:'Comparison · input 0'}).filter({hasText:'comparison:0'}).filter({hasText:'Score 0'}).waitFor();
 await page.getByRole('button',{name:'Inspect baseline evidence for input 3',exact:true}).click();
 await detail.filter({hasText:'pending · 0 started'}).waitFor();
 await page.getByRole('button',{name:'Inspect comparison evidence for input 3',exact:true}).click();
 await detail.filter({hasText:'synthetic failure'}).waitFor();
 await page.getByRole('button',{name:'Next samples',exact:true}).click();
 await page.locator('#pharmt-compared-range').filter({hasText:'21 of 21'}).waitFor();
 await page.getByRole('button',{name:`Inspect baseline evidence for input ${largeIndex}`,exact:true}).click();
 await detail.filter({hasText:`Baseline · input ${largeIndex}`}).filter({hasText:'Unavailable upstream · preparation · pagination control'}).waitFor();
 await page.getByRole('button',{name:'Previous samples',exact:true}).click();
 await baseline.waitFor();
 results.push({control:'comparison pages resolve sparse original indices to both saved sides and distinguish zero, pending, failed and upstream evidence'});
 const comparisonRecipe = page.getByRole('button',{name:'Download comparison recipe',exact:true});
 const recipe = await downloadRecipe(comparisonRecipe,'paired-recipe.json');
 assert.ok(fs.readFileSync(base+'/notebooks/paired-recipe.json','utf8').includes(`"input_index": ${largeIndex},`));
 assert.equal(recipe.operation,'compare');
 assert.deepEqual(recipe.options.ef_fractions,[0.5]);
 assert.equal(recipe.options.baseline.input_mapping.length,4);
 assert.equal(recipe.runs.baseline.file,'baseline.sqlite3');
 const replayed = await cell([
  'with mv.View() as receiver:',
  '    report = receiver.addons.pharmacophoremt.recipes.replay_file("paired-recipe.json")',
 ].join('\n'), '[report["status"], report["result"]["common_subset"]["delta_comparison_minus_baseline"]["AUC"]]');
 assert.deepEqual(replayed,['replayed',-1]);
 results.push({control:'paired metrics keep full arm coverage and valid zero scores', coverage:await coverage.innerText(), metrics:await metrics.innerText()});
 results.push({control:'the downloaded paired recipe replays the same common-subset AUC delta in a separate workspace'});

 const moved = base+'/notebooks/relocated-comparison.sqlite3';
 fs.copyFileSync(base+'/notebooks/comparison.sqlite3', moved);
 await openTask('Replay a recipe');
 await page.locator('#pharmt-replay-file').setInputFiles(base+'/notebooks/paired-recipe.json');
 await page.getByText('Relocated files',{exact:true}).click();
 await page.locator('[data-replay-role="comparison"] input').fill('relocated-comparison.sqlite3');
 await page.getByRole('button',{name:'Replay recipe',exact:true}).click();
 const replaySamples = page.locator('#pharmt-replayed-compared-samples');
 await replaySamples.getByText('Inspect original samples',{exact:true}).click();
 const replayDetail = replaySamples.locator('#pharmt-replayed-compared-detail');
 const replaySide = replaySamples.getByRole('button',{name:'Inspect comparison evidence for input 0',exact:true});
 await replaySide.press('Enter');
 await replayDetail.filter({hasText:'comparison:0'}).filter({hasText:'Score 0'}).waitFor();
 fs.appendFileSync(moved, Buffer.from([0]));
 await replaySide.click();
 await replayDetail.filter({hasText:'The byte size differs from the recipe'}).waitFor();
 await replaySamples.getByRole('button',{name:'Inspect baseline evidence for input 0',exact:true}).click();
 await replayDetail.filter({hasText:'baseline:0'}).filter({hasText:'Score 1'}).waitFor();
 await comparison.click();
 await detail.filter({hasText:'comparison:0'}).filter({hasText:'Score 0'}).waitFor();
 results.push({control:'replayed rows use the verified relocated file, independently of the live comparison and the other replayed arm'});
 await page.screenshot({path:base+'/saved-run-comparison.png'});

 const incomplete = JSON.parse(fs.readFileSync(path,'utf8'));
 incomplete.comparison.input_mapping.pop();
 await upload.setInputFiles({name:'incomplete.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(incomplete))});
 await compare.click();
 await page.getByText(/map every declared work item exactly once/).waitFor();
 assert.equal(await page.locator('#pharmt-run-comparison').getByRole('table',{name:'Paired metrics'}).count(),0);
 assert.equal(await comparisonRecipe.isVisible(),false);
 assert.equal(await page.locator('#pharmt-compared-samples').isVisible(),false);
 results.push({control:'incomplete mapping reports the native error and clears stale metrics'});
}
async function inspectFloatingLeaveOneOut(){
 await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await selectAddonOn(page);
 const panel = page.locator('.pharmt-panel');
 await openTask('Validate prepared ligands', panel);
 await panel.getByLabel('Validation method',{exact:true}).selectOption('loo');
 await panel.locator('#pharmt-validation-aligned').check();
 const active = panel.getByLabel('Active ligand selections, one per line',{exact:true});
 const review = panel.getByRole('button',{name:'Review validation',exact:true});
 const run = panel.getByRole('button',{name:'Run reviewed validation',exact:true});
 const report = panel.locator('#pharmt-validation-report');
 const open = panel.getByRole('button',{name:'Open floating round fits',exact:true});
 const runCohort = async starts => {
  await active.fill(starts.map(index => `atom_index >= ${index} and atom_index < ${index + 3}`).join('\n'));
  await review.click();
  await run.click();
 };
 await runCohort([0,3,6]);
 await report.filter({hasText:'3 of 3 retrieved · recall 1'}).waitFor();
 await open.click();
 await panel.locator('#pharmt-loo-plot-status').filter({hasText:'Round fits opened'}).waitFor();
 await cell('view.set_panel_mode("addons", expanded=False)', 'True');
 const chart = page.getByRole('region',{name:'Leave-one-out round fits',exact:true});
 const first = chart.getByRole('button',{name:'Held-out ligand 1 · Fit 1',exact:true});
 const second = chart.getByRole('button',{name:'Held-out ligand 2 · Fit 1',exact:true});
 await first.focus();
 await first.press('ArrowRight');
 assert.equal(await second.evaluate(button => document.activeElement === button),true);
 await second.press('Enter');
 const secondTitle = 'Held-out ligand 2 · source structure 0';
 await page.locator('[data-molsysviewer-result]').filter({hasText:secondTitle}).locator('canvas').waitFor();
 const opened = await cell([
  'host = view.addons.manager.presentations',
  'presented, = host.records()',
  'child = host.get(presented["id"])',
  'expected = ph.validation.inspect_last_leave_one_out_round(1)',
  'saved = ph.validation.export_panel_evidence()',
  'coords = puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[presented["title"], coords.round(8).tolist(), len(child.shapes.tags()) == expected["round"]["pharmacophore"].n_interaction_sites, expected["held_out_atom_indices"]]');
 assert.deepEqual(opened,[secondTitle,[[[0,0,0],[0.15,0,0],[0.3,0,0]]],true,[3,4,5]]);
 results.push({control:'Keyboard selection opened the exact second held-out placement and hypothesis among tied fits.',opened});

 const preserved = await cell([
  'view.set_structure(1)',
  'ph.validation.open_panel_evidence(saved)',
 ].join('\n'), '[host.records()[0]["id"] == presented["id"], view.current_structure_index]');
 assert.deepEqual(preserved,[true,1]);
 await chart.waitFor({state:'detached'});
 await cell('host.close(presented["id"])\ncard = ph.validation.plot_last_leave_one_out_rounds()', 'len(host.records())');
 await first.click();
 const firstTitle = 'Held-out ligand 1 · source structure 0';
 await page.locator('[data-molsysviewer-result]').filter({hasText:firstTitle}).locator('canvas').waitFor();
 const restored = await cell([
  'restored, = host.records()',
  'coords = puw.get_value(msm.get(host.get(restored["id"]).molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[coords.round(8).tolist(), view.current_structure_index, view.shapes.tags()]');
 assert.deepEqual(restored,[[[[0,0,0],[0.15,0,0],[0.3,0,0]]],1,['unrelated-control']]);
 results.push({control:'The Python chart recovered the captured round from detached evidence after a source structure change.',restored});

 await cell('host.close(restored["id"])\nview.set_structure(0)\nview.set_panel_mode("addons", expanded=True)', 'True');
 await selectAddonOn(page);
 if (!await active.isVisible()) await openTask('Validate prepared ligands', panel);
 await runCohort([0,3,9]);
 await report.filter({hasText:'0 of 3 retrieved'}).waitFor();
 await chart.waitFor({state:'detached'});
 await panel.locator('#pharmt-loo-plot-note').filter({hasText:'2 of 3 rounds have no recorded fit'}).waitFor();
 await open.click();
 await cell('view.set_panel_mode("addons", expanded=False)', 'True');
 await chart.getByRole('button',{name:'Held-out ligand 3 · Fit 0',exact:true}).waitFor();
 assert.equal(await chart.getByRole('button',{name:/Held-out ligand/}).count(),1);
 results.push({control:'A measured zero is plotted at its original input index, and rounds without hypotheses are counted separately.'});
}

async function inspectFloatingRetrospective(){
 await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await selectAddonOn(page);
 const panel = page.locator('.pharmt-panel');
 await openTask('Validate prepared ligands', panel);
 await panel.locator('#pharmt-model').selectOption({index:1});
 const selections = [0,3,6,9].map(index => `atom_index >= ${index} and atom_index < ${index + 3}`);
 await panel.getByLabel('Active ligand selections, one per line',{exact:true}).fill(selections.slice(0,3).join('\n'));
 await panel.getByLabel('Decoy ligand selections, one per line',{exact:true}).fill(selections[3]);
 await cell([
  'from pharmacophoremt.screening import PoseEvaluator',
  'from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError',
  'evaluate = PoseEvaluator.evaluate',
  'def fail_one(self, molecular_system, *, pose_id, **options):',
  '    if pose_id == 1:',
  '        raise PoseEvaluationError(pose_id=pose_id, stage="recognition", reason="fixture recognition failure")',
  '    return evaluate(self, molecular_system, pose_id=pose_id, **options)',
  'PoseEvaluator.evaluate = fail_one',
 ].join('\n'), 'True');
 await panel.getByRole('button',{name:'Review validation',exact:true}).click();
 await panel.getByRole('button',{name:'Run reviewed validation',exact:true}).click();
 await panel.locator('#pharmt-validation-report').filter({hasText:'3 of 4 evaluated · 1 failed'}).waitFor();
 const threshold = panel.getByLabel('Score threshold',{exact:true});
 const plot = panel.getByRole('button',{name:'Plot scores at or above threshold',exact:true});
 await threshold.fill('');
 assert.equal(await plot.isDisabled(),true);
 await threshold.fill('1');
 await plot.click();
 await panel.locator('#pharmt-retrospective-plot-status').filter({hasText:'Scores opened'}).waitFor();
 const chart = page.getByRole('region',{name:'Retrospective scores ≥ 1.0',exact:true});
 await threshold.fill('0');
 await chart.waitFor();
 assert.equal(await chart.getByRole('button',{name:/checked_pose_coverage@1/}).count(),2);
 await cell([
  'saved = ph.validation.export_panel_evidence()',
  'def no_recalculation(*args, **kwargs):',
  '    raise AssertionError("Opening retained evidence must not rerun evaluation.")',
  'PoseEvaluator.evaluate = no_recalculation',
  'view.set_panel_mode("addons", expanded=False)',
 ].join('\n'), 'True');
 const first = chart.getByRole('button',{name:'Active 1 · checked_pose_coverage@1 1',exact:true});
 const third = chart.getByRole('button',{name:'Active 3 · checked_pose_coverage@1 1',exact:true});
 await first.focus();
 await first.press('ArrowRight');
 assert.equal(await third.evaluate(button => document.activeElement === button),true);
 await third.press('Enter');
 const activeTitle = 'Active 3 · source structure 0';
 await page.locator('[data-molsysviewer-result]').filter({hasText:activeTitle}).locator('canvas').waitFor();
 const opened = await cell([
  'host = view.addons.manager.presentations',
  'record, = host.records()',
  'child = host.get(record["id"])',
  'retained = ph.validation.inspect_last_retrospective_ligand(2)',
  'coords = puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm").round(8).tolist()',
 ].join('\n'), '[record["title"], coords, retained["ligand_atom_indices"], len(child.shapes.tags()) == retained["inspection"]["query"].n_interaction_sites]');
 assert.deepEqual(opened,[activeTitle,[[[0,0,0],[0.15,0,0],[0.3,0,0]]],[6,7,8],true]);
 results.push({control:'The inclusive threshold held two equal scores and opened Active 3 by original input identity.',opened});

 const detached = await cell([
  'view.set_structure(1)',
  'ph.validation.open_panel_evidence(saved)',
  'failed = ph.validation.inspect_last_retrospective_ligand(1)',
 ].join('\n'), '[host.records()[0]["id"] == record["id"], failed["inspection"], failed["evaluation"]["status"]]');
 assert.deepEqual(detached,[true,null,'failed']);
 await chart.waitFor({state:'detached'});
 await cell('host.close(record["id"])\ncard = ph.validation.plot_last_retrospective_scores(threshold=0)', 'True');
 const restoredChart = page.getByRole('region',{name:'Retrospective scores ≥ 0.0',exact:true});
 const zero = restoredChart.getByRole('button',{name:'Decoy 1 · checked_pose_coverage@1 0',exact:true});
 await zero.click();
 assert.equal(await restoredChart.getByRole('button',{name:/checked_pose_coverage@1/}).count(),3);
 const negativeTitle = 'Decoy 1 · source structure 0';
 await page.locator('[data-molsysviewer-result]').filter({hasText:negativeTitle}).locator('canvas').waitFor();
 const restored = await cell([
  'record, = host.records()',
  'coords = puw.get_value(msm.get(host.get(record["id"]).molsys, coordinates=True), to_unit="nm").round(8).tolist()',
 ].join('\n'), '[record["title"], coords, view.current_structure_index, view.shapes.tags()]');
 assert.deepEqual(restored,[negativeTitle,[[[2,0,0],[2.15,0,0],[2.3,0,0]]],1,['unrelated-control']]);
 results.push({control:'The imported cohort plotted a measured zero and reopened its exact decoy without rerunning evaluation.',restored});
}

async function validateCohortAndPlot(){
 await openTask('Validate prepared ligands');
 await page.locator('#pharmt-model').selectOption({index:1});
 const selections = [0,3,6,9].map(index => `atom_index >= ${index} and atom_index < ${index + 3}`);
 await page.getByLabel('Active ligand selections, one per line',{exact:true}).fill(selections.slice(0,3).join('\n'));
 await page.getByLabel('Decoy ligand selections, one per line',{exact:true}).fill(selections[3]);
 const review = page.getByRole('button',{name:'Review validation',exact:true});
 const run = page.getByRole('button',{name:'Run reviewed validation',exact:true});
 const report = page.locator('#pharmt-validation-report');
 await cell([
  'from pharmacophoremt.screening import PoseEvaluator',
  'from pharmacophoremt._private.smonitor.exceptions import PoseEvaluationError',
  'original_evaluate = PoseEvaluator.evaluate',
  'def fail_one(self, molecular_system, *, pose_id, **options):',
  '    if pose_id == 1:',
  '        raise PoseEvaluationError(pose_id=pose_id, stage="recognition", reason="fixture recognition failure")',
  '    return original_evaluate(self, molecular_system, pose_id=pose_id, **options)',
  'PoseEvaluator.evaluate = fail_one',
 ].join('\n'), 'None');
 await review.click();
 await run.click();
 const table = page.getByRole('table',{name:'Last retrospective cohort'});
 const decoy = table.getByRole('row',{name:/Decoy 1/});
 const failed = table.getByRole('row',{name:/Active 2/});
 const threshold = page.getByRole('spinbutton',{name:'Score threshold'});
 const thresholdSummary = page.locator('#pharmt-threshold-summary');
 await decoy.getByRole('cell',{name:'Below',exact:true}).waitFor();
 assert.deepEqual(await decoy.getByRole('cell').allTextContents(),['0','Below','not matched','Select atoms']);
 assert.match(await failed.innerText(),/Unscored.*fixture recognition failure/s);
 assert.ok((await report.innerText()).includes('AUC 1'));
 const exportEvidence = page.getByRole('button',{name:'Download validation evidence',exact:true});
 const retrospectiveEvidence = await downloadRecipe(exportEvidence,'retrospective-evidence.json');
 assert.equal(retrospectiveEvidence.format,'pharmacophoremt.validation-evidence@1');
 assert.deepEqual(retrospectiveEvidence.body.report.scores,[1,1,0]);
 results.push({control:'retrospective uses the selected prepared cohort', report:await report.innerText()});
 await threshold.fill('1');
 await thresholdSummary.filter({hasText:'2 of 2 scored actives and 0 of 1 scored decoys at or above · 1 unscored'}).waitFor();
 await threshold.fill('');
 await thresholdSummary.filter({hasText:'Enter a score threshold from 0 to 1.'}).waitFor();
 assert.equal(await threshold.getAttribute('aria-invalid'),'true');
 await threshold.fill('0');
 await thresholdSummary.filter({hasText:'2 of 2 scored actives and 1 of 1 scored decoys at or above · 1 unscored'}).waitFor();
 await decoy.getByRole('cell',{name:'At or above',exact:true}).waitFor();
 await failed.getByRole('cell',{name:'Unscored',exact:true}).waitFor();
 const selectDecoy = decoy.getByRole('button',{name:'Select atoms for Decoy 1'});
 const selectionStatus = page.locator('#pharmt-retrospective-status');
 await selectDecoy.press('Enter');
 await selectionStatus.filter({hasText:'Selected 3 ligand atoms.'}).waitFor();
 assert.equal(await threshold.inputValue(),'0');
 await page.locator('#pharmt-retrospective-evidence').screenshot({path:base+'/retrospective-threshold.png'});
 assert.deepEqual(await cell('PoseEvaluator.evaluate = original_evaluate','list(view.active_selection.atom_indices)'),[9,10,11]);
 await cell('view.set_structure(1)','view.current_structure_index');
 await failed.getByRole('button',{name:'Select atoms for Active 2'}).click();
 await selectionStatus.filter({hasText:'Return to the evaluated molecular system and structure.'}).waitFor();
 assert.deepEqual(await cell('view.set_structure(0)','list(view.active_selection.atom_indices)'),[9,10,11]);
 results.push({control:'threshold endpoints preserve ties, include the valid zero and exclude a failed input; keyboard selection resolves the original atoms and refuses a different structure'});

 await page.getByLabel('Validation method',{exact:true}).selectOption('loo');
 await page.locator('#pharmt-validation-aligned').check();
 await review.click();
 await run.click();
 await page.waitForFunction(() => document.querySelector('#pharmt-validation-report')?.textContent?.includes('3 of 3 retrieved · recall 1'));
 assert.equal(await table.isVisible(),false);
 const retained = await cell('', 'ph.validation.last_panel_report()["report"]["n_retrieved"]');
 assert.equal(retained,3);
 results.push({control:'native leave-one-out retains three rounds', report:await report.innerText()});
 const rounds = page.locator('#pharmt-loo-rounds');
 const heldOut = rounds.getByLabel('Held-out ligand',{exact:true});
 await heldOut.selectOption('1');
 const round = rounds.locator('#pharmt-loo-detail');
 await round.filter({hasText:'Training ligands 1, 3'}).filter({hasText:'Held-out source atoms 3, 4, 5'}).waitFor();
 await rounds.getByText('Inspect round pose evidence',{exact:true}).click();
 await rounds.getByRole('columnheader',{name:'Local ligand atoms',exact:true}).waitFor();
 const group = rounds.getByLabel('Round evidence group',{exact:true});
 await group.selectOption('clashes');
 await rounds.getByText('No sites in this group',{exact:true}).waitFor();
 await group.selectOption('assignments');
 await rounds.getByRole('columnheader',{name:'Distance (nm)',exact:true}).waitFor();
 await rounds.getByRole('button',{name:'Select held-out atoms',exact:true}).press('Enter');
 await rounds.getByText('Selected 3 held-out atoms.',{exact:true}).waitFor();
 const poses = rounds.locator('#pharmt-loo-poses');
 await poses.getByRole('button',{name:'Prepare round pose view',exact:true}).click();
 await poses.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const opened = await cell([
  'host = view.addons.manager.presentations',
  'presentation, = host.records()',
  'child = host.get(presentation["id"])',
  'local = ph.validation.inspect_last_leave_one_out_round(1)',
  'coords = puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[presentation["title"], presentation["destination"], coords.round(8).tolist(), list(view.active_selection.atom_indices), len(child.shapes.tags()) == local["round"]["pharmacophore"].n_interaction_sites, view.shapes.tags()]');
 assert.deepEqual(opened,['Held-out ligand 2 · source structure 0','notebook',[[[0,0,0],[0.15,0,0],[0.3,0,0]]],[3,4,5],true,['unrelated-control']]);
 results.push({control:'a selected leave-one-out round exposes native pose evidence and opens the exact held-out geometry and hypothesis independently',opened});
 await cell('host.close(presentation["id"])','len(host.records())');
 const looEvidence = await downloadRecipe(exportEvidence,'loo-evidence.json');
 assert.deepEqual(looEvidence.body.ligand_atom_indices,[[0,1,2],[3,4,5],[6,7,8]]);
 const openEvidence = page.getByLabel('Open validation evidence',{exact:true});
 const fileStatus = page.locator('#pharmt-validation-file-status');
 await openEvidence.setInputFiles(base+'/notebooks/retrospective-evidence.json');
 await fileStatus.filter({hasText:'Opened detached validation evidence.'}).waitFor();
 await decoy.getByRole('cell',{name:'Below',exact:true}).waitFor();
 assert.equal(await decoy.getByRole('button').count(),0);
 assert.match(await failed.innerText(),/Unscored.*fixture recognition failure/s);
 await openEvidence.setInputFiles(base+'/notebooks/loo-evidence.json');
 await rounds.waitFor();
 await heldOut.selectOption('1');
 await round.filter({hasText:'Training ligands 1, 3'}).waitFor();
 assert.equal(await rounds.getByRole('button',{name:'Select held-out atoms',exact:true}).isVisible(),false);
 await poses.getByRole('button',{name:'Prepare round pose view',exact:true}).click();
 await poses.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const reopened = await cell([
  'restored, = host.records()',
  'coords = puw.get_value(msm.get(host.get(restored["id"]).molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[restored["title"], restored["destination"], coords.round(8).tolist(), list(view.active_selection.atom_indices), view.shapes.tags()]');
 assert.deepEqual(reopened,['Held-out ligand 2 · source structure 0','notebook',[[[0,0,0],[0.15,0,0],[0.3,0,0]]],[3,4,5],['unrelated-control']]);
 await cell('host.close(restored["id"])','len(host.records())');
 looEvidence.body.structure_index = 1;
 await openEvidence.setInputFiles({name:'changed.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(looEvidence))});
 await fileStatus.filter({hasText:'Validation evidence differs from its recorded identity.'}).waitFor();
 assert.match(await round.innerText(),/source structure 0/);
 results.push({control:'both validation documents reopen, preserve original input identities and recover the examined round pose from embedded snapshots',reopened});
 await page.getByLabel('Minimum consensus sites',{exact:true}).fill('8');
 await review.click();
 await run.click();
 await report.filter({hasText:'0 of 3 retrieved'}).waitFor();
 await heldOut.selectOption('0');
 await round.filter({hasText:'No hypothesis was returned for this training set.'}).waitFor();
 assert.equal(await rounds.getByRole('button',{name:'Select held-out atoms',exact:true}).isVisible(),true);
 assert.equal(await poses.isVisible(),false);
 assert.equal(await rounds.locator('#pharmt-loo-evidence').isVisible(),false);
 results.push({control:'a round without a hypothesis retains its inputs and offers the held-out atom selection'});

 await toggle();
 const scores = await cell([
  'from pharmacophoremt.screening import get_screening_score',
  'scores = [get_screening_score(ph.screening.evaluate(validation_query, selection="atom_index < 3", structure_index=index), score_method="checked_pose_coverage") for index in range(3)]',
  'frame_events = []',
  'view.on_frame_change(frame_events.append)',
  'view.trajectory_plot.show({"Checked pose coverage": scores}, title="PHMT frame scores", tag="phmt-frame-scores")',
 ].join('\n'), 'scores');
 assert.deepEqual(scores,[1,0,1]);
 const svg = page.locator('[data-molsysviewer-datacard="phmt-frame-scores"] svg:has(polyline)');
 await clickPlotFrame(svg,1);
 const destination = await cell('', '[view.current_structure_index, frame_events[-1]["frame"] if frame_events else None]');
 assert.deepEqual(destination,[1,1]);
 results.push({control:'a click on the floating score plot changes the authoritative Viewer frame', scores, destination});
 await page.screenshot({path:base+'/pharmacophore-frame-plot.png'});
}
async function inspectLinkedFrameScores(){
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 await page.getByTitle('Dock panel (Split)',{exact:true}).click();
 await page.getByTitle('Float panel',{exact:true}).waitFor({state:'visible'});
 await openSource('review_frame_scores');
 await page.locator('#pharmt-model').selectOption({index:1});
 await page.locator('#pharmt-selection').fill('atom_index < 3');
 await page.getByRole('button',{name:'Review structure scores',exact:true}).click();
 await page.waitForFunction(() => document.querySelector('#pharmt-result')?.textContent?.includes('all 3 loaded structures'));
 await confirmReviewedAction();
 const card = page.locator('[data-molsysviewer-datacard^="pharmacophoremt:frame-scores:"]');
 const report = page.locator('#pharmt-frame-report');
 const svg = card.locator('svg:has(polyline)');
 await card.waitFor({state:'visible'});
 await page.waitForFunction(() => document.querySelector('#pharmt-frame-report')?.textContent?.includes('Structure 0 · Validation query · coverage 1'));
 const header = card.locator('[data-molsysviewer-datacard-header]');
 await header.scrollIntoViewIfNeeded();
 const chart = await header.boundingBox();
 assert.ok(chart);
 const handleX = chart.x + chart.width * 0.70;
 const handleY = chart.y + chart.height * 0.5;
 await page.mouse.move(handleX, handleY);
 await page.mouse.down();
 await page.mouse.move(handleX + chart.width * 0.55, handleY, {steps:8});
 await page.mouse.up();
 const movedChart = await header.boundingBox();
 assert.ok(movedChart && movedChart.x > chart.x + chart.width * 0.3);
 await clickPlotFrame(svg,1);
 await page.waitForFunction(() => document.querySelector('#pharmt-frame-report')?.textContent?.includes('Structure 1 · Validation query · coverage 0'));
 await report.scrollIntoViewIfNeeded();
 const first = await report.innerText();
 assert.ok(first.includes('Missing essential sites: [') && first.includes('not_matched'));
 const inspector = page.locator('#pharmt-score-evidence');
 await inspector.getByText('Inspect selected structure',{exact:true}).click();
 const group = inspector.getByLabel('Structure evidence',{exact:true});
 await group.selectOption('missing');
 await inspector.getByRole('button',{name:'Focus evaluated query site 0'}).waitFor();
 assert.match(await inspector.locator('#pharmt-score-table').innerText(), /hydrophobicity/);
 results.push({control:'the plot selected structure 1 and its retained missing essential site', report:first});

 await clickPlotFrame(svg,2);
 await report.filter({hasText:'Structure 2 · Validation query · coverage 1'}).waitFor();
 await inspector.locator('#pharmt-score-outcome').filter({hasText:'not_matched · fit 1'}).waitFor();
 const assignment = inspector.locator('#pharmt-score-table tbody tr');
 assert.ok(Math.abs(Number(await assignment.locator('td').last().innerText()) - 0.02) < 1e-8);
 await group.selectOption('clashes');
 const status = inspector.locator('#pharmt-score-status');
 const other = await cell('other = ph.models.add(model, name="Other revision")', 'other');
 await page.locator('#pharmt-model').selectOption(other);
 await inspector.getByRole('button',{name:'Show evaluated query',exact:true}).click();
 await status.filter({hasText:'Showing the evaluated query.'}).waitFor();
 await inspector.getByRole('button',{name:'Select clash atom 2',exact:true}).click();
 await status.filter({hasText:'Selected 1 ligand atom.'}).waitFor();
 await inspector.getByRole('button',{name:'Focus evaluated query site 1'}).click();
 await status.filter({hasText:'Focused query site 1.'}).waitFor();
 await page.locator('canvas').first().scrollIntoViewIfNeeded();
 await page.waitForTimeout(800);
 const evidence = await cell([
  'import asyncio, math',
  'scored = ph.screening.frame_score_report()',
  'for _ in range(50):',
  '    target = (view.camera.get_snapshot() or {}).get("target", [])',
  '    if len(target) == 3 and all(math.isclose(a,b,abs_tol=0.05) for a,b in zip(target,[3.2,0,0])): break',
  '    await asyncio.sleep(0.1)',
 ].join('\n'), '[view.current_structure_index, view.active_selection.atom_indices, scored["frames"][2]["report"]["excluded_volume_clashes"][0]["atom_index"], list(ph._overlays), scored["model_id"], target, view.shapes.contains("unrelated-control")]');
 assert.deepEqual(evidence.slice(0,3),[2,[2],2]);
 assert.deepEqual(evidence[3],[evidence[4]]);
 assert.ok(evidence[5]?.length === 3 && evidence[5].every((x,i)=>Math.abs(x-[3.2,0,0][i])<0.05), `Camera target: ${evidence[5]}`);
 assert.equal(evidence[6],true);
 results.push({control:'structure 2 retained full coverage with an exclusion clash, selected its original atom and focused the evaluated query', atom:evidence[2], target:evidence[5]});
 await page.screenshot({path:base+'/linked-frame-scores.png'});

 await remount();
 await openSource('review_frame_scores');
 await page.waitForFunction(() => document.querySelector('#pharmt-frame-report')?.textContent?.includes('Structure 2 · Validation query · coverage 1'));
 await page.getByRole('button',{name:'Clear structure scores',exact:true}).click();
 await card.waitFor({state:'detached'});
 await report.waitFor({state:'hidden'});
 results.push({control:'remount retains the inspected structure and clear removes the addon card'});
}

async function inspectPortableFrameScores(){
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 await openSource('review_frame_scores');
 await page.locator('#pharmt-model').selectOption({index:1});
 await page.locator('#pharmt-selection').fill('atom_index < 3');
 await openTask('Replay options');
 await page.getByLabel('Save molecular snapshot',{exact:true}).fill('score-source.h5msm');
 await page.getByRole('button',{name:'Review structure scores',exact:true}).click();
 await page.locator('#pharmt-result').filter({hasText:'all 3 loaded structures'}).waitFor();
 await confirmReviewedAction();
 const recipe = await downloadRecipe(page.getByRole('button',{name:'Download source recipe',exact:true}),'frame-score-recipe.json');
 assert.equal(recipe.operation,'score_frames');
 assert.equal(recipe.options.score_method,'checked_pose_coverage@1');
 assert.deepEqual(recipe.options.selection,[0,1,2]);
 assert.equal(await page.locator('[data-molsysviewer-datacard^="pharmacophoremt:frame-scores:"]').count(),0);
 await cell('view.set_structure(2)', 'view.current_structure_index');
 fs.renameSync(base+'/notebooks/score-source.h5msm',base+'/notebooks/relocated-trajectory.h5msm');
 await openTask('Replay a recipe');
 await page.getByLabel('Recipe JSON',{exact:true}).setInputFiles(base+'/notebooks/frame-score-recipe.json');
 await page.getByText('Relocated files',{exact:true}).click();
 await page.locator('[data-replay-role="source"] input').fill('relocated-trajectory.h5msm');
 await page.getByRole('button',{name:'Replay recipe',exact:true}).click();
 await page.locator('#pharmt-replay-report').filter({hasText:'Structure 1 · coverage 0'}).waitFor();
 await page.getByRole('button',{name:'Prepare a view of scored structures',exact:true}).click();
 const popupPromise = page.waitForEvent('popup');
 await page.getByRole('button',{name:'Open scored structures in a window',exact:true}).click();
 const popup = await popupPromise;
 popup.on('pageerror',error => errors.push(`Trajectory popup: ${error}`));
 const svg = popup.locator('[data-molsysviewer-datacard^="pharmacophoremt:frame-scores:"] svg:has(polyline)');
 await clickPlotFrame(svg,1);
 const control = await cell([
   'import asyncio',
   'host = view.addons.manager.presentations',
   'record, = host.records()',
   'child = host.get(record["id"])',
   'for _ in range(20):',
   '    if child.current_structure_index == 1: break',
   '    await asyncio.sleep(0.1)',
   'evidence = child.addons.pharmacophoremt.screening.frame_score_report()',
 ].join('\n'),'[view.current_structure_index, child.current_structure_index, host.records()[0]["destination"], evidence["source_sha256"], [row["score"] for row in evidence["frames"]], view.shapes.tags()]');
 assert.deepEqual(control,[2,1,'window',recipe.source.sha256,[1,0,1],['unrelated-control']]);
 await popup.screenshot({path:base+'/portable-trajectory-popup.png'});
 await popup.close();
 assert.deepEqual(await cell('for _ in range(20):\n    if not host.records(): break\n    await asyncio.sleep(0.1)', 'host.records()'),[]);
 results.push({control:'a relocated trajectory recipe keeps its scores and uses independent window frame authority',frames:control.slice(0,3),scores:control[4]});
}

async function selectAddonOn(target){
 const addTab = '[data-molsysviewer-addon-workspace-tab=pharmacophoremt]';
 const card = '[data-molsysviewer-addon-card=pharmacophoremt]';
 await target.waitForFunction(selector => {
  if ([...document.querySelectorAll(selector)].some(node => node.getClientRects().length)) return true;
  const addons = [...document.querySelectorAll('button')].find(button =>
    button.textContent.trim()==='Add-ons' && button.getClientRects().length);
  if (addons) addons.click();
  return false;
 }, `.pharmt-panel, ${addTab}, ${card}`);
 if (!await target.locator('.pharmt-panel').isVisible()) {
  const open = target.locator(card).getByRole('button',{name:/^Open/});
  if (await open.isVisible()) await open.click();
  else await target.locator(addTab).click();
 }
 await target.locator('.pharmt-panel').waitFor();
 await openTab('pharmacophore', target);
}

async function openAddonPanelPopup(){
 const panelOpened = page.waitForEvent('popup');
 await page.getByTitle('Popout panel to external window',{exact:true}).click();
 const panel = await panelOpened;
 panel.on('pageerror',error => errors.push(`Add-ons popup: ${error}`));
 await selectAddonOn(panel);
 return panel;
}

async function openAddonCanvasPopup(){
 const trigger = page.getByTitle('Open popup',{exact:true});
 if (!await trigger.isVisible()) {
  const controls = page.getByRole('button',{name:'Show canvas controls',exact:true});
  if (await controls.isVisible()) await controls.press('Enter');
 }
 const canvasOpened = page.waitForEvent('popup');
 await trigger.click();
 const canvas = await canvasOpened;
 canvas.on('pageerror',error => errors.push(`Canvas popup: ${error}`));
 await canvas.locator('canvas').first().waitFor({state:'visible'});
 if (!await canvas.getByRole('button',{name:'Add-ons',exact:true}).isVisible()) {
  const controls = canvas.getByRole('button',{name:'Show canvas controls',exact:true});
  if (await controls.isVisible()) await controls.press('Enter');
  const mode = canvas.getByTitle('Panel mode (N / W)',{exact:true});
  if (await mode.isVisible()) await mode.press('Enter');
 }
 await selectAddonOn(canvas);
 return canvas;
}

async function inspectHostPopups(){
 const [first, second] = await cell([
  'view.set_panel_mode("addons", expanded=True)',
  'ph = view.addons.pharmacophoremt',
  'first = ph.models.add_site("sphere", "hb acceptor", center="[0, 0, 0] nm", radius="0.2 nm", name="Panel query")',
  'second = ph.models.add_site("sphere", "hydrophobicity", center="[0.4, 0, 0] nm", radius="0.2 nm", name="Canvas query")',
 ].join('\n'), '[first, second]');
 await selectAddonOn(page);
 const canvas = await openAddonCanvasPopup();
 const panel = await openAddonPanelPopup();
 const endpoints = await cell([
  'import asyncio',
  'def endpoint_for(mode):',
  '    return next(key for key, kind in view._endpoint_transfers.modes.items() if kind == mode)',
  'old_endpoint, canvas_endpoint = (endpoint_for(mode) for mode in ("panel", "canvas"))',
  'old_panel = view._active_panel_widgets[old_endpoint][2]',
  'canvas_panel = view._active_panel_widgets[canvas_endpoint][2]',
  'retired_callback = old_panel._frame_callback',
  'deliver_reply = old_panel.send',
  'held_replies = []',
  'def postpone_inspection(message, buffers=None):',
  '    if message.get("sites"):',
  '        held_replies.append((message, buffers))',
  '    else:',
  '        deliver_reply(message, buffers)',
  'old_panel.send = postpone_inspection',
 ].join('\n'), '[old_panel in ph._panels, canvas_panel in ph._panels, retired_callback in view._frame_change_callbacks]');
 assert.deepEqual(endpoints,[true,true,true]);
 const inspect = async (target, model) => {
  await chooseModel(model, target);
  await openTask('Site evidence and display settings', target);
 };
 await inspect(panel,first);
 const buffered = await cell([
  'for _ in range(40):',
  '    if held_replies: break',
  '    await asyncio.sleep(0.1)',
 ].join('\n'), '[len(held_replies), held_replies[0][0]["sites"] if held_replies else ""]');
 assert.equal(buffered[0],1);
 assert.match(buffered[1],/hb acceptor/);
 await inspect(canvas,second);
 await canvas.locator('#pharmt-sites').filter({hasText:'hydrophobicity'}).waitFor();
 assert.equal(await panel.locator('#pharmt-sites').textContent(),'');

 await panel.locator('#pharmt-render').click();
 await panel.locator('#pharmt-status').filter({hasText:'Rendered.'}).waitFor();
 assert.deepEqual((await cell('', 'view.shapes.tags()')).sort(),['pharmt-site:0','pharmt-site:1','unrelated-control']);
 await panel.close();
 const retired = await cell([
  'for _ in range(100):',
  '    if old_endpoint not in view._active_panel_widgets: break',
  '    await asyncio.sleep(0.1)',
 ].join('\n'), '[old_endpoint in view._active_panel_widgets, old_panel in ph._panels, retired_callback in view._frame_change_callbacks, view._active_panel_widgets[canvas_endpoint][2] is canvas_panel]');
 assert.deepEqual(retired,[false,false,false,true]);
 await canvas.locator('#pharmt-clear').click();
 const cleared = await cell([
   'for _ in range(30):',
   '    if view.shapes.tags() == ["unrelated-control"]: break',
   '    await asyncio.sleep(0.1)',
 ].join('\n'),'[view.shapes.tags(), sum(event["event"] == "panel_clear_pharmacophore" for event in runtime.event_log)]');
 assert.deepEqual(cleared,[['unrelated-control'],1]);
 results.push({control:'Both popups served separate model inspections. Closing the panel retired its widget and listener while the canvas could still clear only addon figures.'});

 await selectAddonOn(page);
 const replacement = await openAddonPanelPopup();
 const late = await cell([
  'new_endpoint = endpoint_for("panel")',
  'new_panel = view._active_panel_widgets[new_endpoint][2]',
  'routed = []',
  'send_runtime = view._send_runtime_only',
  'def count_inspection_messages(message, *args, **kwargs):',
  '    if message.get("op") == "addon_panel_message" and message.get("content", {}).get("sites"):',
  '        routed.append(message["content"]["sites"])',
  '    return send_runtime(message, *args, **kwargs)',
  'view._send_runtime_only = count_inspection_messages',
  'try:',
  '    deliver_reply(*held_replies.pop())',
  'finally:',
  '    view._send_runtime_only = send_runtime',
 ].join('\n'), '[new_endpoint != old_endpoint, new_panel is not old_panel, routed]');
 assert.deepEqual(late,[true,true,[]]);
 assert.equal(await replacement.locator('#pharmt-sites').textContent(),'');
 assert.match(await canvas.locator('#pharmt-sites').textContent(),/hydrophobicity/);
 await canvas.close();
 await inspect(replacement,first);
 await replacement.locator('#pharmt-sites').filter({hasText:'hb acceptor'}).waitFor();
 await replacement.close();
 const released = await cell([
  'for _ in range(100):',
  '    if not ({canvas_endpoint, new_endpoint} & view._active_panel_widgets.keys()): break',
  '    await asyncio.sleep(0.1)',
 ].join('\n'), '[canvas_panel in ph._panels, new_panel in ph._panels, view.shapes.tags()]');
 assert.deepEqual(released,[false,false,['unrelated-control']]);
 results.push({control:'A delayed inspection reply from the old widget went to neither live popup. The replacement panel still handled a fresh inspection after closing the canvas.'});
}

async function inspectPlacedPoseEvidence(revision, sourceIdentity, initial) {
 page.setDefaultTimeout(45000);
 const query = fs.existsSync(base+'/notebooks/est-query.json')
  ? 'io.load_json("est-query.json")'
  : 'ph.modeler.from_ligand(selection=ligand)';
 const [built, manual] = await cell([
  `built = ph.models.add(${query}, name="Evaluated EST query")`,
  'manual = ph.models.add(observed, name="Observed EST interface")',
 ].join('\n'), '[built, manual]', 60000);
 await openSource('review_evaluate');
 await page.locator('#pharmt-selection').fill('group_name == "EST"');
 await chooseModel(built);
 await page.getByRole('button',{name:'Review placed pose',exact:true}).click();
 await confirmReviewedAction();
 await page.locator('#pharmt-result').filter({hasText:'matched · fit 1.0'}).waitFor();
 await page.getByText('Inspect placed-pose evidence',{exact:true}).click();
 const table = page.locator('#pharmt-placed-table');
 const ring = table.locator('tbody tr').filter({hasText:'aromatic ring'});
 await ring.waitFor();
 assert.equal(await table.locator('tbody tr').count(),14);
 assert.equal(await table.getByRole('columnheader',{name:'Distance (nm)'}).count(),1);
 assert.equal(Number(await ring.locator('td').last().innerText()),0);
 await chooseModel(manual);
 const status = page.locator('#pharmt-placed-status');
 await page.getByRole('button',{name:'Show evaluated query',exact:true}).click();
 await status.filter({hasText:'Showing the evaluated query.'}).waitFor();
 await ring.getByRole('button',{name:'Select atoms for query site 13'}).click();
 await status.filter({hasText:'Selected 6 ligand atoms.'}).waitFor();
 await cell([
  'focus_requests = []',
  'send_to_view = view._send',
  'def capture_focus(message):',
  '    if message.get("op") == "zoom_to_position":',
  '        focus_requests.append(message["center"])',
  '    send_to_view(message)',
  'view._send = capture_focus',
 ].join('\n'), 'True');
 await ring.getByRole('button',{name:'Focus evaluated query site 13'}).click();
 await status.filter({hasText:'Focused query site 13.'}).waitFor();
 // Keep the canvas in view while the host completes its camera transition.
 await page.locator('canvas').first().scrollIntoViewIfNeeded();
 await page.waitForTimeout(1100);
 const evidence = await cell([
  'import asyncio, math',
  'retained = ph.screening.last_panel_evaluation()',
  'pose = retained["report"]',
  'selected = next(row["atom_indices"] for row in pose["assignments"] if row["site_index"] == 13)',
  'site = ph.models.get(retained["model_id"]).interaction_sites[13]',
  'center = puw.get_value(site.shape.center, to_unit="angstrom").tolist()',
  'for _ in range(80):',
  '    target = (view.camera.get_snapshot() or {}).get("target", [])',
  '    if len(target) == 3 and all(math.isclose(a,b,abs_tol=0.05) for a,b in zip(target,center)): break',
  '    await asyncio.sleep(0.1)',
 ].join('\n'), `[retained["model_id"], len(pose["selected_atom_indices"]), view.active_selection.atom_indices, selected, target, center, focus_requests, ${sourceIdentity}, view.shapes.contains("unrelated-control"), list(ph._overlays)]`);
 assert.deepEqual(evidence.slice(0,2),[built,44]);
 assert.deepEqual(evidence[2],evidence[3]);
 assert.equal(evidence[3].length,6);
 const atSite = coords => coords?.length === 3 && coords.every((x,i)=>Math.abs(x-evidence[5][i])<0.05);
 assert.ok(atSite(evidence[6].at(-1)), `Focus request: ${JSON.stringify(evidence[6])}, expected ${evidence[5]}`);
 assert.ok(atSite(evidence[4]), `Camera target: ${evidence[4]}, expected ${evidence[5]}`);
 assert.deepEqual(evidence.slice(7),[initial[0],true,[built]]);
 const groups = page.getByLabel('Pose evidence',{exact:true});
 await groups.selectOption('missing');
 await page.locator('#pharmt-placed-range').filter({hasText:'No sites in this group'}).waitFor();
 await groups.selectOption('assignments');
 await ring.waitFor();
 results.push({control:'the placed-pose inspector selected the six original EST aromatic atoms and focused the evaluated query after changing the selected revision', assignments:14, selected:evidence[3], target:evidence[4]});
 await page.screenshot({path:base+'/eralpha-placed-evidence.png'});
}

async function inspectEralphaComplex(){
 page.setDefaultTimeout(20000);
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 const revision = page.locator('#pharmt-model');
 const upload = page.locator('#pharmt-file');
 const sourceIdentity = 'hashlib.sha256(np.asarray(puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="nm")).tobytes()).hexdigest()';
 const initial = await cell('import hashlib', `[${sourceIdentity}, view.molsys.get_n_atoms(), view.current_structure_index, view.shapes.tags()]`);
 assert.deepEqual(initial.slice(1),[4047,0,['unrelated-control']]);
 if (process.env.PHMT_BROWSER_POSE_EVIDENCE === '1') {
  await inspectPlacedPoseEvidence(revision, sourceIdentity, initial);
  return;
 }
 await upload.setInputFiles(base+'/notebooks/observed-est.json');
 await revision.locator('option:checked').filter({hasText:'Observed EST interface · 6 sites'}).waitFor({state:'attached'});
 const external = await revision.inputValue();
 console.log('ERα external overlay opened');

 await openTask('Add a site');
 await openTask('Molecular selection and state');
 await page.locator('#pharmt-selection').fill('group_name == "EST"');
 await page.locator('#pharmt-name').fill('Manual EST center');
 await page.locator('#pharmt-geometry').selectOption('sphere');
 await page.locator('#pharmt-feature').selectOption('hydrophobicity');
 await page.locator('#pharmt-anchor').check();
 await page.getByRole('button',{name:'Add site',exact:true}).click();
 await revision.locator('option:checked').filter({hasText:'Manual EST center · 1 site'}).waitFor({state:'attached'});
 const manual = await revision.inputValue();
 console.log('ERα manual site placed');

 await openSource('review_build');
 await page.locator('#pharmt-selection').fill('group_name == "EST"');
 await page.getByRole('button',{name:'Review ligand query',exact:true}).click();
 await page.locator('#pharmt-result').filter({hasText:'44 atoms'}).waitFor();
 await confirmReviewedAction();
 await page.locator('#pharmt-result').filter({hasText:'Query with 14 sites.'}).waitFor();
 await revision.locator('option:checked').filter({hasText:'14 sites'}).waitFor({state:'attached'});
 const built = await revision.inputValue();
 console.log('ERα native ligand query built');


 await openTask('Site evidence and display settings');
 await page.locator('#pharmt-sites').filter({hasText:'aromatic ring · disk'}).waitFor();
 const glyph = await cell([
   `active_model = ph.models.get(${JSON.stringify(built)})`,
   `disk_row, = [row for row in ph._overlays[${JSON.stringify(built)}]['records'] if row['profile']=='disk outline']`,
   'shape, = [shape for shape in view.export_state()["shapes"] if shape["tag"] == disk_row["tag"]]',
   'disk = active_model.interaction_sites[disk_row["index"]].shape',
 ].join('\n'), '[disk_row["index"], shape["op"], float(abs(np.dot(np.array(shape["options"]["normals"][0]), np.asarray(puw.get_value(disk.normal, to_unit="dimensionless")))))]');
 assert.equal(glyph[0],13);
 assert.equal(glyph[1],'add_rings');
 assert.ok(glyph[2] > 1 - 1e-10);
 results.push({control:'loaded the external interface, added a site anchored to EST and displayed the native ligand disk with its expected normal',glyph});

 await openSource('review_evaluate');
 await page.locator('#pharmt-selection').fill('group_name == "EST"');
 await openTask('Replay options');
 await page.locator('#pharmt-source-snapshot').fill('est-capture.h5msm');
 await page.getByRole('button',{name:'Review placed pose',exact:true}).click();
 await confirmReviewedAction();
 await page.locator('#pharmt-result').filter({hasText:'matched · fit 1.0'}).waitFor();
 const placed = await downloadRecipe(page.getByRole('button',{name:'Download source recipe',exact:true}),'est-placed-recipe.json');
 assert.equal(placed.operation,'evaluate');
 assert.equal(placed.options.selection.length,44);
 console.log('ERα placed evaluation downloaded');
 await openTask('Curate a variant');
 await page.getByLabel('Variant name',{exact:true}).fill('EST wider site 0');
 await page.locator('#pharmt-edit-radius').fill('0.2');
 await page.getByRole('button',{name:'Create variant',exact:true}).click();
 await revision.locator('option:checked').filter({hasText:'EST wider site 0 · 14 sites'}).waitFor({state:'attached'});
 const variant = await revision.inputValue();
 await openTask('Site evidence and display settings');
 const saved = await downloadRecipe(page.getByRole('button',{name:'Download JSON',exact:true}),'est-variant.json');
 assert.equal(saved.name,'EST wider site 0');
 assert.ok(fs.statSync(base+'/notebooks/est-variant.json').size > 1024**2);
 const before = await cell('', '[len(ph._models),view.shapes.tags()]');
 for (let reopen=0;reopen<2;reopen++) {
  await chooseModel(built);
  await upload.setInputFiles(base+'/notebooks/est-variant.json');
  await revision.locator('option:checked').filter({hasText:'EST wider site 0 · 14 sites'}).waitFor({state:'attached'});
  assert.equal(await revision.inputValue(),variant);
 }
 assert.deepEqual(await cell('', '[len(ph._models),view.shapes.tags()]'),before);
 await page.locator('#pharmt-last-placed').filter({hasText:placed.query.sha256}).waitFor();
 const check = await cell([
  'retained = ph.screening.last_panel_evaluation()',
  'direct = screening.PoseEvaluator(ph.models.get(retained["model_id"])).evaluate(view.molsys, selection=ligand)',
  'public_hashes = [hashlib.sha256(ph.models.export_json(key).encode("utf-8")).hexdigest() for key in ph._models]',
 ].join('\n'), `[retained["model_id"], retained["query_sha256"], retained["report"]["fit_value"], len(retained["report"]["assignments"]), direct["assignments"] == retained["report"]["assignments"], ${sourceIdentity}, view.current_structure_index, view.shapes.contains('unrelated-control'), sorted(ph._overlays), public_hashes]`);
 assert.deepEqual(check.slice(0,8),[built,placed.query.sha256,1,14,true,initial[0],0,true]);
 assert.deepEqual(check[8],[external,manual,built,variant].sort());
 assert.equal(new Set(check[9]).size,4);
 results.push({control:'evaluated EST against the original query, then reopened the downloaded variant twice with no duplicate revision or glyph', atomCount:4047, fit:check[2], assignments:check[3], variantBytes:fs.statSync(base+'/notebooks/est-variant.json').size});
 await openTask('Replay a recipe');
 await page.getByLabel('Recipe JSON',{exact:true}).setInputFiles(base+'/notebooks/est-placed-recipe.json');
 await page.getByRole('button',{name:'Replay recipe',exact:true}).click();
 await page.locator('#pharmt-replay-report').filter({hasText:'matched · fit 1.0'}).waitFor();
 results.push({control:'replayed the exact original query and captured source after selecting a different variant'});
 await page.screenshot({path:base+'/eralpha-complex-journey.png'});
}

async function inspectSourceReplacement(){
 const [modelId, firstSource] = await cell([
  'from unittest.mock import patch',
  'from pharmacophoremt import pyunitwizard as puw',
  'from pharmacophoremt.screening import PoseEvaluator',
  'from phmt_test_support.absence_inputs import system',
  'source = system("CCC", [[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0]])',
  'source.structures.append(coordinates=puw.quantity([[[1, 0, 0], [1.15, 0, 0], [1.30, 0, 0]]], "nm"))',
  'replacement = system("CCCC", [[0, 0, 0], [0.15, 0, 0], [0.30, 0, 0], [0.45, 0, 0]])',
  'view.load(source, mode="replace")',
  'view.set_panel_mode("addons", expanded=True)',
  'ph = view.addons.pharmacophoremt',
  'query = ph.models.add_site("sphere", "hydrophobicity", center="[0.15, 0, 0] nm", radius="0.06 nm", name="Source check")',
  'calls = []',
  'evaluate = PoseEvaluator.evaluate',
  'def count_evaluation(self, molecular_system, *args, **kwargs):',
  '    calls.append(id(molecular_system))',
  '    return evaluate(self, molecular_system, *args, **kwargs)',
  'evaluation_guard = patch.object(PoseEvaluator, "evaluate", count_evaluation)',
  'evaluation_guard.start()',
 ].join('\n'), '[query, id(view.molsys)]');
 await selectAddonOn(page);
 await chooseModel(modelId);
 await openSource('review_evaluate');
 await page.locator('#pharmt-selection').fill('all');
 const review = page.getByRole('button',{name:'Review placed pose',exact:true});
 const confirm = page.getByRole('button',{name:'Run reviewed operation',exact:true});
 const result = page.locator('#pharmt-result');
 const history = page.locator('#pharmt-last-placed');
 const reviewSource = async (atoms) => {
  await review.click();
  await result.filter({hasText:`Structure 0 · chemical state reference · ${atoms} atoms`}).waitFor();
  await page.waitForFunction(() => !document.querySelector('[data-action="confirm_source"]').disabled);
 };
 await reviewSource(3);
 await confirm.click();
 await result.filter({hasText:'matched · fit 1.0'}).waitFor();
 assert.deepEqual(await cell('original_receipt = ph.screening.last_panel_evaluation()',
  '[calls, original_receipt["report"]["selected_atom_indices"]]'),[[firstSource],[0,1,2]]);
 const historicalLabel = await history.textContent();
 const rejectOldReview = async () => {
  await confirm.click();
  await result.filter({hasText:'Review the current system, structure and selection before running.'}).waitFor({timeout:8000});
  assert.equal(await confirm.isDisabled(),true);
  assert.equal(await history.textContent(),historicalLabel);
  assert.deepEqual(await cell('', '[calls, ph.screening.last_panel_evaluation() == original_receipt]'),[[firstSource],true]);
 };
 await reviewSource(3);
 assert.equal(await cell('view.set_structure(1)', 'view.current_structure_index'),1);
 await rejectOldReview();

 assert.equal(await cell('view.set_structure(0)', 'view.current_structure_index'),0);
 await reviewSource(3);
 const secondSource = await cell('view.load(replacement, mode="replace")', 'id(view.molsys)');
 assert.notEqual(secondSource,firstSource);
 await rejectOldReview();
 await page.getByText('Inspect placed-pose evidence',{exact:true}).click();
 const select = page.getByRole('button',{name:'Select atoms for query site 0',exact:true});
 await select.click();
 await page.locator('#pharmt-placed-status').filter({hasText:'Return to the evaluated molecular system and structure'}).waitFor();
 assert.deepEqual(await cell('', 'view.active_selection.atom_indices'),[]);
 results.push({control:'Changing structure and replacing the system both invalidate the reviewed operation. The earlier evidence remains readable and cannot select atoms in the replacement.'});

 await reviewSource(4);
 await confirm.click();
 await result.filter({hasText:'matched · fit 1.0'}).waitFor();
 await select.click();
 await page.locator('#pharmt-placed-status').filter({hasText:'Selected 1 ligand atom.'}).waitFor();
 const recovered = await cell([
  'new_receipt = ph.screening.last_panel_evaluation()',
  'evaluation_guard.stop()',
 ].join('\n'), '[calls, new_receipt["report"]["selected_atom_indices"], view.active_selection.atom_indices, original_receipt["query_sha256"] == new_receipt["query_sha256"]]');
 assert.deepEqual(recovered,[[firstSource,secondSource],[0,1,2,3],[1],true]);
 results.push({control:'A new review evaluated the four-atom replacement and selected the correct atom, while using the original query revision.',atoms:recovered[1],selected:recovered[2]});
}

function observeSiteCanvases(){
 function observe(module){
  const controller = module.MolSysViewerController;
  const create = controller.create;
  controller.create = async function (...args){
   const result = await create.apply(this,args);
   result.plugin.canvas3dContext.canvas.ownerDocument.defaultView.phmtSiteCanvas = result;
   return result;
  };
 }
 let runtime;
 Object.defineProperty(window,'__molsysviewer_anywidget_runtime__',{
  configurable:true,
  get:() => runtime,
  set(value){
   runtime = value;
   if (value?.module?.MolSysViewerController) observe(value.module);
  },
 });
 const open = window.open.bind(window);
 window.open = (...args) => {
  const popup = open(...args);
  if (!popup) return popup;
  const append = popup.Node.prototype.appendChild;
  popup.Node.prototype.appendChild = function (node){
   if (node.tagName === 'SCRIPT' && node.type === 'module' && node.textContent.includes('await boot(module)'))
    node.textContent = node.textContent.replace('await boot(module)', `(${observe})(module);await boot(module)`);
   return append.call(this,node);
  };
  return popup;
 };
}

async function pickSiteCenter(surface, centerX, siteKey){
 const projected = await surface.waitForFunction(x => {
  const controller = window.phmtSiteCanvas;
  const scene = controller?.plugin.canvas3d;
  const loading = document.getElementById('molsysviewer-loading');
  if (!scene || scene.camera.transition.inTransition || loading?.getClientRects().length) {
   window.phmtPickProjection = null;
   return null;
  }
  const canvas = controller.plugin.canvas3dContext.canvas;
  const rect = canvas.getBoundingClientRect();
  const {projectionView:m,viewport} = scene.camera;
  const w = m[3] * x + m[15];
  const horizontal = viewport.x + ((m[0] * x + m[12]) / w + 1) * viewport.width / 2;
  const vertical = viewport.y + ((m[1] * x + m[13]) / w + 1) * viewport.height / 2;
  const point = {
   x: Math.round(rect.left + horizontal * rect.width / canvas.width),
   y: Math.round(rect.top + (canvas.height - vertical) * rect.height / canvas.height),
  };
  const now = performance.now();
  const previous = window.phmtPickProjection;
  if (previous?.centerX !== x || previous.x !== point.x || previous.y !== point.y) {
   window.phmtPickProjection = {...point,centerX:x,time:now};
   return null;
  }
  if (now - previous.time < 350 || document.elementFromPoint(point.x,point.y) !== canvas) return null;
  const hit = scene.getLoci(scene.identify([point.x - rect.left,point.y - rect.top])?.id);
  return hit.loci?.kind === 'group-loci' && hit.loci.shape.sourceData?.kind === 'pharmacophore' ? point : null;
 },centerX).catch(async error => {
  const observed = await surface.evaluate(() => {
   const controller = window.phmtSiteCanvas;
   const point = window.phmtPickProjection;
   return {
    canvas: document.querySelectorAll('canvas').length,
    controller: Boolean(controller),
    loading: Boolean(document.getElementById('molsysviewer-loading')?.getClientRects().length),
    point,
    hitElement: point && document.elementFromPoint(point.x,point.y)?.tagName,
    camera: controller?.plugin.canvas3d.camera.getSnapshot(),
   };
  });
  throw new Error(`Native site at ${centerX} Å was not pickable. ${JSON.stringify(observed)}`,{cause:error});
 });
 const point = await projected.jsonValue();
 await projected.dispose();
 await surface.mouse.move(point.x,point.y);
 await surface.mouse.click(point.x,point.y);
 await surface.waitForFunction(key => window.phmtSiteCanvas?.currentActiveSelection?.items
  .some(item => item.entity_ref === key),siteKey);
}

async function inspectPickedSiteCenters(){
 const show = page.getByRole('button',{name:'Show pickable site centers',exact:true});
 const centerStatus = page.locator('#pharmt-site-center-status');
 const selected = page.locator('#pharmt-picked-site');
 const openPanel = async () => {
  await cell('view.set_panel_mode("addons", expanded=True)', 'True');
  await selectAddonOn(page);
 };
 const modelId = await cell([
  'ph = view.addons.pharmacophoremt',
  'query = Pharmacophore(name="Acceptor centers")',
  'for x, weight in [(-2, 1.0), (2, 2.0)]:',
  '    site = HBAcceptorSphere(center=f"[{x},0,0] nm", radius="0.2 nm")',
  '    site.weight = weight',
  '    query.add_interaction_site(site)',
  'revision = ph.models.add(query)',
  'events = []',
  'view.on_click(events.append)',
 ].join('\n'), 'revision');
 await openPanel();
 await chooseModel(modelId);
 await show.click();
 await centerStatus.filter({hasText:'Click a site center'}).waitFor();
 await cell([
  'def options():',
  '    return next(row["options"] for row in view.build_popup_scene_snapshot("canvas") if row.get("options", {}).get("site_keys") == ["0", "1"])',
  'first_render = options()',
  'view.shapes.resolve(first_render["site_pick"]["shape_reference"]).focus(duration="0 ms", extra_radius="1.2 nm")',
  'view.set_panel_mode("addons", expanded=False)',
 ].join('\n'), 'True');
 const source = page.locator('[data-molsysviewer-canvas-output]').first();
 await source.locator('canvas').first().scrollIntoViewIfNeeded();
 await pickSiteCenter(page,-20,'0');
 const first = await cell('', '[ph.scene.last_picked_site()["model_id"], ph.scene.last_picked_site()["site_index"], ph.scene.last_picked_site()["weight"]]');
 assert.deepEqual(first,[modelId,0,1]);
 await source.locator('canvas').first().scrollIntoViewIfNeeded();
 await pickSiteCenter(page,20,'1');
 await openPanel();
 await selected.filter({hasText:'Site 1'}).filter({hasText:'weight 2'}).waitFor();
 results.push({control:'The notebook selected both exact site indices from one same-feature batch.'});
 await cell('view.set_panel_mode("addons", expanded=False)', 'True');
 await source.getByRole('button',{name:'Show canvas controls'}).press('Enter');
 const opened = page.waitForEvent('popup');
 await source.getByTitle('Open popup',{exact:true}).click();
 const popup = await opened;
 popup.on('pageerror',error => errors.push(String(error)));
 await popup.locator('canvas').first().waitFor();
 await page.bringToFront();
 await cell('view.shapes.resolve(first_render["site_pick"]["shape_reference"]).focus(duration="0 ms", extra_radius="1.2 nm")', 'True');
 await popup.bringToFront();
 await popup.locator('.pharmt-panel').waitFor();
 await popup.getByTitle('Close (Esc)',{exact:true}).click();
 await popup.locator('.pharmt-panel').waitFor({state:'hidden'});
 await pickSiteCenter(popup,-20,'0');
 await page.bringToFront();
 await openPanel();
 await selected.filter({hasText:'Site 0'}).filter({hasText:'weight 1'}).waitFor();
 await popup.close();
 results.push({control:'Picking the first center in the external canvas updated the inspected site in the notebook.'});

 await show.click();
 await selected.filter({hasText:/^$/}).waitFor({state:'attached'});
 const ignored = await cell([
  'saved_event = {"event": "interaction_click", "kind": "shape", "atom_indices": [], "entity_ref": "0", "site_pick": {**first_render["site_pick"], "index": 0}}',
  'view._handle_frontend_event(saved_event)',
 ].join('\n'), '[ph.scene.last_picked_site(), events[-1]["pick_status"], view.shapes.resolve(first_render["site_pick"]["shape_reference"]) is None]');
 assert.deepEqual(ignored,[null,'stale_shape',true]);
 await page.getByRole('button',{name:'Clear site centers',exact:true}).click();
 assert.deepEqual(await cell('', '[ph.scene.last_picked_site(), view.shapes.tags()]'),[null,['unrelated-control']]);
 results.push({control:'A retired rendering could not set the inspected site. Clearing the center batch preserved the caller shape.'});
}

async function placeSitesOnWorkPlane(){
 const source = page.locator('[data-molsysviewer-canvas-output]').first();
 const region = surface => surface.getByRole('region',{name:'Place a point on the work plane'});
 async function dragAndConfirm(area,surface){
  const target = region(area);
  const confirm = target.getByRole('button',{name:'Confirm point',exact:true});
  const ghost = target.locator('[data-molsysviewer-placement-ghost]');
  await target.scrollIntoViewIfNeeded();
  const start = await target.evaluate(element => {
   const bounds = element.getBoundingClientRect();
   for (const fraction of [0.36,0.18,0.7]) {
    const x = bounds.left + bounds.width * fraction;
    const y = bounds.top + bounds.height * 0.46;
    if (document.elementFromPoint(x,y) === element && document.elementFromPoint(x+45,y+15) === element) return {x,y};
   }
   return null;
  });
  assert.ok(start,'The placement surface must receive the drag.');
  await surface.mouse.move(start.x,start.y);
  await ghost.waitFor().catch(async error => {
   const status = await target.locator('[data-molsysviewer-placement-position]').innerText();
   throw new Error(`The placement preview is unavailable: ${status}`,{cause:error});
  });
  const before = await ghost.boundingBox();
  await surface.mouse.down();
  await surface.mouse.move(start.x+45,start.y+15,{steps:5});
  assert.equal(await confirm.isEnabled(),false);
  await surface.mouse.up();
  const after = await ghost.boundingBox();
  assert.ok(before && after && Math.abs(after.x-before.x)>35);
  await confirm.click();
  await target.waitFor({state:'detached'});
 }
 await cell('ph = view.addons.pharmacophoremt\nview.set_panel_mode("addons", expanded=True)', 'view.molsys is None');
 await selectAddonOn(page);
 await openTask('Add a site');
 await page.getByText('Place on a work plane',{exact:true}).click();
 await page.locator('#pharmt-name').fill('Placed acceptor');
 await page.locator('#pharmt-geometry').selectOption('sphere');
 await page.locator('#pharmt-unit').selectOption('nm');
 await page.locator('#pharmt-radius').fill('0.15');
 await page.locator('#pharmt-plane-point').fill('0, 0, 0');
 await page.getByRole('button',{name:'Place on canvas',exact:true}).click();
 await region(source).waitFor();
 assert.equal(await cell('', 'len(ph._models)'),0);
 await page.getByTitle('Minimize',{exact:true}).click();
 await dragAndConfirm(source,page);
 await page.getByTitle('Restore',{exact:true}).click();
 await page.locator('#pharmt-placement-status').filter({hasText:'Site added.'}).waitFor();
 const empty = await cell([
  'from pharmacophoremt import pyunitwizard as puw',
  'revision, = ph._models',
  'placed = ph.models.describe(revision)["sites"][0]',
 ].join('\n'), '[ph.models.get(revision).name, placed["features"], placed["center"], placed["radius"], "unrelated-control" in view.shapes.tags()]');
 assert.equal(empty[0],'Placed acceptor');
 assert.deepEqual(empty[1],['hb acceptor']);
 assert.ok(Math.abs(empty[2][2])<1e-8 && Math.abs(empty[3]-0.15)<1e-8);
 assert.equal(empty[4],true);
 results.push({control:'The Add-ons panel placed a sphere on the empty canvas with the requested plane and radius.',center_nm:empty[2]});

 await page.getByRole('button',{name:'Place on canvas',exact:true}).click();
 await page.getByTitle('Minimize',{exact:true}).click();
 await region(source).getByRole('button',{name:'Cancel',exact:true}).click();
 await page.getByTitle('Restore',{exact:true}).click();
 assert.deepEqual(await cell('', 'list(ph._models)'),[await page.locator('#pharmt-model').inputValue()]);
 await cell([
  'import molsysmt as msm',
  'import numpy as np',
  'with mv.demo["pentalanine"] as loaded:',
  '    view.load(loaded.molsys, mode="replace")',
  'view.player.go_to_structure(2)',
  'coordinates = puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="angstrom").copy()',
  'plane = np.asarray(coordinates[2]).mean(axis=0)',
  'commits = []',
  'def place_cylinder(canvas):',
  '    return ph.models.place_site("cylinder", "included volume", plane_point=puw.quantity(plane, "angstrom"), plane_normal=[0, 0, 1], radius="1.5 angstrom", end=puw.quantity(plane + [0, 0, 3], "angstrom"), model_id=revision, canvas=canvas, on_commit=commits.append)',
  'view.set_panel_mode("addons", expanded=False)',
 ].join('\n'), 'view.current_structure_index');
 await source.getByRole('button',{name:'Show canvas controls'}).press('Enter');
 const opened = page.waitForEvent('popup');
 await source.getByTitle('Open popup',{exact:true}).click();
 const popup = await opened;
 popup.on('pageerror',error => errors.push(String(error)));
 await popup.locator('canvas').first().waitFor();
 await popup.locator('#molsysviewer-loading').waitFor({state:'detached'});
 await page.bringToFront();
 await cell('identifier = place_cylinder("popup")', 'len(ph._models)');
 await popup.bringToFront();
 await region(popup).waitFor();
 const popupPanel = popup.getByTitle('Minimize',{exact:true});
 if (await popupPanel.isVisible()) await popupPanel.click();
 await dragAndConfirm(popup,popup);
 await page.bringToFront();
 const loaded = await cell([
  'created, = commits',
  'site = ph.models.get(created).interaction_sites[1]',
  'start = puw.get_value(site.shape.start, to_unit="angstrom")',
 ].join('\n'), '[site.shape_name, bool(abs(start[2] - plane[2]) < 1e-7), ph.models.get(revision).n_interaction_sites, len(ph._models)]');
 assert.deepEqual(loaded,['cylinder',true,1,2]);
 results.push({control:'Python placed the cylinder start through the external canvas and extended the exact registered revision.'});

 await cell('identifier = place_cylinder("popup")', 'True');
 await region(popup).waitFor();
 await popup.close();
 await source.getByRole('button',{name:'Show canvas controls'}).press('Enter');
 await source.getByTitle('Open popup',{exact:true}).waitFor();
 await cell('identifier = place_cylinder("primary")', 'True');
 await region(source).waitFor();
 await cell('view.player.go_to_structure(1)', 'view.current_structure_index');
 await region(source).waitFor({state:'detached'});
 const limits = await cell('', '[len(commits), len(ph._models), bool(np.array_equal(puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="angstrom"), coordinates))]');
 assert.deepEqual(limits,[1,2,true]);
 results.push({control:'Cancellation, closing the owning canvas and changing structure create no revision. The molecular coordinates remain exact.'});
}

async function inspectStudioShapeHistory(){
 const openAddon = async () => {
  await cell('view.set_panel_mode("addons", expanded=True)', 'True');
  await selectAddonOn(page);
 };
 const openShapes = async () => {
  await cell('view.set_workspace("core")\nview.set_panel_mode("navigate", expanded=True)', 'True');
  await page.locator('[data-molsysviewer-group-panel-tab="shapes"]').click();
 };
 await cell([
  'from pharmacophoremt import io',
  'ph = view.addons.pharmacophoremt',
  'for label, center in [("Primary", "[0, 0, 0] nm"), ("Secondary", "[0.8, 0, 0] nm")]:',
  '    query = Pharmacophore(name=label)',
  '    query.add_interaction_site(HBAcceptorSphere(center=center, radius="0.2 nm"))',
  '    io.to_json(query, label.lower() + ".json")',
 ].join('\n'), 'view.molsys.get_n_atoms()');
 await openAddon();
 const upload = page.locator('#pharmt-file');
 const model = page.locator('#pharmt-model');
 await upload.setInputFiles(base+'/notebooks/primary.json');
 await model.locator('option:checked').filter({hasText:'Primary · 1 site'}).waitFor({state:'attached'});
 const primary = await model.inputValue();
 await upload.setInputFiles(base+'/notebooks/secondary.json');
 await model.locator('option:checked').filter({hasText:'Secondary · 1 site'}).waitFor({state:'attached'});
 const secondary = await model.inputValue();
 const [old, other, references] = await cell([
  `primary, secondary = ${JSON.stringify([primary,secondary])}`,
  'original_handles = [ph._overlays[key]["records"][0]["layer"] for key in (primary, secondary)]',
  'references = [getattr(layer, "reference", None) for layer in original_handles]',
 ].join('\n'), '[original_handles[0].tag, original_handles[1].tag, references]');
 const rename = 'studio-renamed-primary';
 const shapeRow = tag => page.locator(`[data-molsysviewer-shape-tag="${tag}"]`);
 const sceneAction = async action => {
  await page.locator('canvas').first().click({button:'right', position:{x:10,y:10}});
  await page.locator(`[data-molsysviewer-context-action="${action}_scene"]`).click();
 };
 await openShapes();
 await page.locator(`[data-molsysviewer-shape-more="${old}"]`).click();
 await page.locator(`[data-molsysviewer-shape-rename="${old}"]`).fill(rename);
 await page.locator(`[data-molsysviewer-shape-rename-confirm="${old}"]`).click();
 await shapeRow(rename).waitFor();
 await openAddon();
 const overlay = page.locator('#pharmt-overlay');
 const status = page.locator('#pharmt-overlay-status');
 const focus = page.getByRole('button',{name:'Focus site',exact:true});
 await openTask('Manage scene overlays');
 await overlay.selectOption(primary);
 await page.locator('#pharmt-overlay-site').fill('0');
 await focus.click();
 await status.filter({hasText:'Focused site 0.'}).waitFor();
 await openShapes();
 await page.locator(`[data-molsysviewer-shape-delete="${rename}"]`).click();
 await shapeRow(rename).waitFor({state:'detached'});
 assert.deepEqual(await cell('', 'sorted(view.shapes.tags())'),[other,'unrelated-control'].sort());
 await sceneAction('undo');
 await shapeRow(rename).waitFor();
 const restored = await cell('', `[sorted(view.shapes.tags()), view.shapes.get(${JSON.stringify(rename)}) is original_handles[0], view.shapes.get(${JSON.stringify(other)}) is original_handles[1]]`);
 assert.deepEqual(restored,[[rename,other,'unrelated-control'].sort(),false,false]);
 results.push({control:'Studio rename preserved the addon site binding. Delete spared the other model; Undo restored both graphics with new handles.',restored});

 if (references.every(Boolean)) {
  await openAddon();
  for (const key of [primary,secondary]) {
   await openTask('Manage scene overlays');
   await overlay.selectOption(key);
   await page.locator('#pharmt-overlay-site').fill('0');
   await focus.click();
   await status.filter({hasText:'Focused site 0.'}).waitFor();
  }
  assert.deepEqual(await cell('', '[view.history.can_redo(), [view.shapes.resolve(ref).tag for ref in references]]'),[true,[rename,other]]);
  await openShapes();
  await sceneAction('redo');
  await shapeRow(rename).waitFor({state:'detached'});
  assert.deepEqual(await cell('', '[view.shapes.resolve(references[0]) is None, view.shapes.resolve(references[1]).tag]'),[true,other]);
  await sceneAction('undo');
  await shapeRow(rename).waitFor();
  await openAddon();
  await openTask('Manage scene overlays');
  await overlay.selectOption(primary);
  await page.locator('#pharmt-overlay-site').fill('0');
  await page.getByRole('button',{name:'Hide site',exact:true}).click();
  assert.deepEqual(await cell('', '[view.shapes.resolve(ref).info()["visible"] for ref in references]'),[false,true]);
  await page.getByRole('button',{name:'Show site',exact:true}).click();
  assert.deepEqual(await cell('', '[view.shapes.resolve(ref).info()["visible"] for ref in references]'),[true,true]);
  results.push({control:'After Undo and Redo, original references followed both restored handles. Addon focus and visibility acted on the restored graphics.'});

  await openShapes();
  await page.locator(`[data-molsysviewer-shape-delete="${rename}"]`).click();
  await shapeRow(rename).waitFor({state:'detached'});
  assert.equal(await cell([
   'with view.attributed_to("pharmacophoremt"):',
   `    replacement = view.shapes.add_sphere(center="[0, 0, 0] nm", radius="0.2 nm", tag=${JSON.stringify(rename)}, layer_tag=original_handles[0].layer_tag)`,
  ].join('\n'), 'replacement.reference != references[0]'),true);
  await openAddon();
  await openTask('Manage scene overlays');
  await overlay.selectOption(primary);
  await page.locator('#pharmt-overlay-site').fill('0');
  await focus.click();
  await status.filter({hasText:'Show this site before focusing it.'}).waitFor();
  await chooseModel(primary);
  await page.getByRole('button',{name:'Show',exact:true}).click();
  await page.locator('#pharmt-work-status').filter({hasText:'Display: sphere'}).waitFor();
  const safe = await cell([
   'redrawn = ph._overlays[primary]["records"][0]["layer"]',
   'ph.scene.remove(primary)',
  ].join('\n'), `[view.shapes.get(${JSON.stringify(rename)}) is replacement, view.shapes.resolve(redrawn.reference) is None, sorted(view.shapes.tags())]`);
  assert.deepEqual(safe,[true,true,[rename,other,'unrelated-control'].sort()]);
  results.push({control:'A new shape with the same tag, owner and group was left untouched by addon focus, redraw and removal.'});
  return;
 }

 await openAddon();
 await openTask('Manage scene overlays');
 await overlay.selectOption(primary);
 await page.locator('#pharmt-overlay-site').fill('0');
 await focus.click();
 await status.filter({hasText:'Studio restored or replaced graphics'}).waitFor({timeout:7000});
 await chooseModel(primary);
 await page.getByRole('button',{name:'Show',exact:true}).click();
 await page.locator('#pharmt-work-status').filter({hasText:'Studio restored or replaced graphics'}).waitFor({timeout:7000});
 assert.deepEqual(await cell('', 'sorted(view.shapes.tags())'),restored[0]);
 await openShapes();
 await page.locator(`[data-molsysviewer-shape-delete="${rename}"]`).click();
 await shapeRow(rename).waitFor({state:'detached'});
 await openAddon();
 await chooseModel(primary);
 await page.getByRole('button',{name:'Show',exact:true}).click();
 await page.locator('#pharmt-work-status').filter({hasText:'Display: sphere'}).waitFor();
 const recovered = await cell('', `[len(ph._models), len(view.shapes.tags()), view.shapes.contains(${JSON.stringify(other)}), view.shapes.contains("unrelated-control"), view.shapes.contains(${JSON.stringify(rename)})]`);
 assert.deepEqual(recovered,[2,3,true,true,false]);
 results.push({control:'The addon refused an unverified handle, then redrew the selected model after Studio removed its restored graphics.',recovered});
}

async function inspectBindingSiteAssociation(){
 const initial = await cell('view.set_panel_mode("addons", expanded=True)',
  '[view.molsys.get_n_atoms(), len(view.shapes.tags()), len(ph._overlays), ph._frame_source_identity()]');
 assert.deepEqual(initial.slice(0,3),[3,3,1]);
 await selectAddonOn(page);
 await openTask('Open a BindingSite association');
 const site = page.getByLabel('Saved BindingSite JSON',{exact:true});
 const hypothesis = page.getByLabel('Exact hypothesis JSON',{exact:true});
 const open = page.getByRole('button',{name:'Open association',exact:true});
 const status = page.locator('#pharmt-binding-site-status');
 await open.click();
 await status.filter({hasText:'Choose both JSON documents'}).waitFor();
 await site.setInputFiles(base+'/notebooks/site-S1.json');
 const original = fs.readFileSync(base+'/notebooks/hypothesis-H.json');
 await hypothesis.setInputFiles({
  name:'changed.json',mimeType:'application/json',buffer:Buffer.concat([original,Buffer.from('\n')]),
 });
 await open.click();
 await status.filter({hasText:'exact saved hypothesis bytes'}).waitFor();
 assert.deepEqual(await cell('', '[len(ph._models),len(view.shapes.tags())]'),[0,3]);
 await hypothesis.setInputFiles(base+'/notebooks/hypothesis-H.json');
 await open.click();
 await status.filter({hasText:'Retained projection source atoms [[1, 0]]'}).waitFor();
 assert.match(await status.textContent(),/Original region atoms \[1\]/);
 assert.match(await status.textContent(),/Recognition context atoms \[0, 1, 2\]/);
 assert.match(await status.textContent(),/Current molecular applicability has not been assessed/);
 const revision = await page.locator('#pharmt-model').inputValue();
 assert.deepEqual(await cell('', '[len(ph._models),len(view.shapes.tags())]'),[1,3]);
 await page.getByRole('button',{name:'Show',exact:true}).click();
 await page.locator('#pharmt-work-status').filter({hasText:'Display: sphere'}).waitFor();
 const shown = await cell([
  `model_id = ${JSON.stringify(revision)}`,
  'site, = ph.models.get(model_id).interaction_sites',
  'shape = ph._overlays[model_id]["records"][0]["layer"]',
 ].join('\n'),
 '[len(view.shapes.tags()), shape.tag in view.shapes.tags(), puw.get_value(site.center, to_unit="nm").tolist(), float(puw.get_value(site.radius, to_unit="nm")), view.shapes.contains("unrelated-control"), ph._frame_source_identity()]');
 assert.deepEqual(shown.slice(0,5),[4,true,[0.28,0,0],0.02,true]);
 assert.deepEqual(shown[5],initial[3]);
 await page.locator('canvas').first().screenshot({path:base+'/binding-site-case-h.png'});
 await remount();
 await chooseModel(revision);
 await openTask('Site evidence and display settings');
 await page.locator('#pharmt-sites').filter({hasText:'Retained projection source atoms [[1, 0]]'}).waitFor();
 assert.deepEqual(await cell('', '[len(ph._models),len(view.shapes.tags())]'),[1,4]);
 results.push({control:'Pharmacophore.show opened the original system and its linked overlay',atoms:initial[0]});
 results.push({control:'the panel refused changed hypothesis bytes, kept the saved provenance, and only rendered the registered hypothesis on request',sourceUnchanged:true});
 results.push({control:'the native hypothesis retained its geometry and original region, context and retained projection across remount',center:shown[2],radius:shown[3]});
}

async function inspectEmptyCanvas(){
 page.setDefaultTimeout(20000);
 const openAddon = async () => {
  assert.equal(await cell('view.set_panel_mode("addons", expanded=True)', 'view.molsys is None'),true);
  await selectAddonOn(page);
 };
 const captureCanvas = async (filename) => {
  await toggle();
  await page.locator('.pharmt-panel').waitFor({state:'hidden'});
  const capture = await page.locator('canvas').first().screenshot({path:base+'/'+filename});
  await openAddon();
  return capture;
 };
 await openAddon();
 assert.deepEqual(await cell('', 'view.shapes.tags()'),['unrelated-control']);
 const revision = page.locator('#pharmt-model');
 const overlay = page.locator('#pharmt-overlay');
 await page.locator('#pharmt-file').setInputFiles(base+'/notebooks/canvas-model.json');
 await revision.locator('option:checked').filter({hasText:'Imported diagram · 2 sites'}).waitFor({state:'attached'});
 const imported = await revision.inputValue();
 await page.getByRole('button',{name:'Focus site 0',exact:true}).waitFor();
 await openSource('review_consensus');
 await page.locator('#pharmt-ligands').fill('atom_index < 10');
 await openSource('review_evaluate');
 assert.equal(await page.locator('#pharmt-model').inputValue(),imported);
 assert.equal(await page.locator('#pharmt-ligands').count(),0);
 await openTab('screening');
 await page.locator('#pharmt-prepared').waitFor();
 await openTab('results');
 await page.locator('#pharmt-run').waitFor();
 await openTab('build');
 assert.equal(await page.locator('#pharmt-source-method').inputValue(),'review_consensus');
 assert.equal(await page.locator('#pharmt-ligands').inputValue(),'atom_index < 10');
 await openTab('pharmacophore');
 results.push({control:'Native task tabs retain the model and restore the local builder draft.'});
 const camera = await cell([
  'snapshot = view.camera.get_snapshot() or {}',
  'snapshot.update(position=[6, 8, 38], target=[1, 2, 3], up=[0, 1, 0])',
  'view.camera.set_snapshot(snapshot)',
 ].join('\n'), 'view.camera.get_snapshot()');
 const before = await captureCanvas('empty-imported.png');
 await openTask('Add a site');
 await page.locator('#pharmt-name').fill('Loose aromatic site');
 await page.locator('#pharmt-geometry').selectOption('disk');
 await page.locator('#pharmt-feature').selectOption('aromatic ring');
 await page.locator('#pharmt-center').fill('2, 4, 6');
 await page.locator('#pharmt-direction').fill('0, 1, 0');
 await page.getByRole('button',{name:'Add site',exact:true}).click();
 await revision.locator('option:checked').filter({hasText:'Loose aromatic site · 1 site'}).waitFor({state:'attached'});
 const loose = await revision.inputValue();
 const drawn = await cell(`loose_tag = ph._overlays[${JSON.stringify(loose)}]['records'][0]['tag']`,
  '[view.molsys is None, view.camera.get_snapshot(), [s["options"] for s in view.export_state()["shapes"] if s["tag"] == loose_tag]]');
 assert.equal(drawn[0],true);
 assert.deepEqual(drawn[1].position,camera.position);
 assert.deepEqual(drawn[1].target,camera.target);
 assert.deepEqual(drawn[2][0].centers,[[2,4,6]]);
 assert.deepEqual(drawn[2][0].normals,[[0,1,0]]);
 assert.notDeepEqual(await captureCanvas('empty-authored.png'),before);

 if (process.env.PHMT_BROWSER_FILLED_DISKS === '1') {
  const model = JSON.stringify(loose);
  const native = await cell([
   'snapshot = view.camera.get_snapshot() or {}',
   'snapshot.update(position=[2, 24, 6], target=[2, 4, 6], up=[0, 0, 1])',
   'view.camera.set_snapshot(snapshot)',
  ].join('\n'), `ph.models.export_json(${model})`);
  await chooseModel(loose);
  await openTask('Site evidence and display settings');
  await page.getByLabel('Site body opacity',{exact:true}).fill('0.3');
  const show = page.getByRole('button',{name:'Apply display settings',exact:true});
  await show.click();
  await page.locator('#pharmt-work-status').filter({hasText:'Display: disk outline'}).waitFor();
  const outline = await captureCanvas('aromatic-disk-outline.png');

  await chooseModel(loose);
  await openTask('Site evidence and display settings');
  await page.getByLabel('Site body opacity',{exact:true}).fill('0.3');
  await page.getByRole('checkbox',{name:'Fill aromatic disks'}).check();
  await show.click();
  await page.locator('#pharmt-work-status').filter({hasText:'Display: filled aromatic disk'}).waitFor();
  const boundary = await cell(
   `filled_tag = ph._overlays[${model}]["records"][0]["tag"]`,
   `[next(s["options"] for s in view.export_state()["shapes"] if s["tag"] == filled_tag), ph.models.export_json(${model}), view.shapes.contains("unrelated-control")]`,
  );
  assert.deepEqual(boundary[0].centers,[[2,4,6]]);
  assert.deepEqual(boundary[0].directions,[[0,1,0]]);
  assert.deepEqual(boundary[0].alphas,[0.3]);
  assert.equal(boundary[1],native);
  assert.equal(boundary[2],true);
  assert.notDeepEqual(await captureCanvas('aromatic-disk-filled.png'),outline);
  results.push({control:'the panel replaced a ring with the oriented native aromatic glyph at the requested opacity', alpha:0.3});
  return;
 }

 await openTask('Manage scene overlays');
 await overlay.selectOption(loose);
 await page.locator('#pharmt-overlay-site').fill('0');
 const focusSite = page.getByRole('button',{name:'Focus site',exact:true});
 const focusStatus = page.locator('#pharmt-overlay-status');
 await focusSite.click();
 await focusStatus.filter({hasText:'Focused site 0.'}).waitFor();
 const target = await cell([
  'import asyncio, math',
  'async def focused_target():',
  '    for attempt in range(160):',
  '        target = (view.camera.get_snapshot() or {}).get("target", [])',
  '        if len(target) == 3 and all(math.isclose(a, b, abs_tol=0.01) for a, b in zip(target, [2, 4, 6])):',
  '            return target',
  '        await asyncio.sleep(0.1)',
  '    return target',
  'target = await focused_target()',
 ].join('\n'), 'target');
 assert.equal(target.length,3);
 assert.ok(target.every((x,i)=>Math.abs(x-[2,4,6][i])<0.01), `Unexpected focus target: ${target}`);
 await page.getByRole('button',{name:'Hide site',exact:true}).click();
 await focusSite.click();
 await focusStatus.filter({hasText:'Show this site before focusing it.'}).waitFor();
 results.push({control:'the addon focused the rendered ring and refused to focus a hidden site', target});

 await page.getByRole('button',{name:'Hide',exact:true}).click();
 await remount();
 await revision.locator('option').filter({hasText:'Loose aromatic site'}).waitFor({state:'attached'});
 await openTask('Manage scene overlays');
 await overlay.selectOption(loose);
 assert.equal(await cell('', 'next(s["hidden"] for s in view.export_state()["shapes"] if s["tag"] == loose_tag)'),true);
 await page.getByRole('button',{name:'Remove overlay',exact:true}).click();
 await overlay.locator(`option[value="${loose}"]`).waitFor({state:'detached'});
 assert.deepEqual(await cell('', '[len(view.shapes.tags()), view.shapes.contains("unrelated-control"), len(ph._models)]'),[3,true,2]);
 results.push({control:'an empty canvas displayed imported and authored geometry, preserved the selected camera and restored hidden state across panel remount', imported, loose});

 const panel = await openAddonPanelPopup();
 await chooseModel(loose, panel);
 await panel.getByRole('button',{name:'Show',exact:true}).click();
 await panel.locator('#pharmt-work-status').filter({hasText:'disk outline'}).waitFor();
 assert.deepEqual(await cell('', '[len(view.shapes.tags()), view.shapes.contains("unrelated-control")]'),[4,true]);
 await panel.close();
 const canvas = await openAddonCanvasPopup();
 const popupOverlays = canvas.locator('#pharmt-overlay');
 await popupOverlays.selectOption(loose);
 await canvas.getByRole('button',{name:'Remove overlay',exact:true}).click();
 await popupOverlays.locator(`option[value="${loose}"]`).waitFor({state:'detached'});
 await canvas.close();
 assert.deepEqual(await cell('', '[len(view.shapes.tags()), view.shapes.contains("unrelated-control"), view.molsys is None]'),[3,true,true]);
 results.push({control:'the panel-only popup drew the authored geometry and the canvas popup removed its overlay from the same empty scene'});
}

async function reopenWorkspaceProject(){
 await openTask('Save and reopen a project');
 const manifest = page.locator('#pharmt-project-path');
 const query = page.locator('#pharmt-project-query');
 const run = page.locator('#pharmt-project-run');
 const open = page.getByRole('button',{name:'Reopen project',exact:true});
 const status = page.locator('#pharmt-project-status');
 await manifest.fill('project.json');
 await query.fill('project-query.json');
 await run.fill('project-results.sqlite3');
 await page.getByRole('button',{name:'Save project manifest',exact:true}).click();
 await status.filter({hasText:'Saved project for run browser:project'}).waitFor();

 await query.fill('');
 await run.fill('');
 const prefix = base+'/notebooks/';
 fs.renameSync(prefix+'project-query.json',prefix+'moved-query.json');
 const bytes = fs.readFileSync(prefix+'project-results.sqlite3');
 fs.renameSync(prefix+'project-results.sqlite3',prefix+'moved-results.sqlite3');
 fs.writeFileSync(prefix+'project-results.sqlite3',Buffer.concat([Buffer.from('!'),bytes.subarray(1)]));
 await open.click();
 await status.filter({hasText:'Query · project-query.json · missing'}).waitFor();
 assert.ok((await status.innerText()).includes('Run · project-results.sqlite3 · changed'));
 assert.equal(await page.locator('#pharmt-model option').count(),1);
 assert.equal(await page.locator('#pharmt-run option').count(),1);
 results.push({control:'missing query and changed result leave the current view untouched'});

 await query.fill('moved-query.json');
 await run.fill('moved-results.sqlite3');
 await open.click();
 await status.filter({hasText:'Reopened the query and saved run browser:project'}).waitFor();
 assert.match(await page.locator('#pharmt-model option:checked').innerText(),/Original project query/);
 await openTask('Saved screening runs');
 await page.getByRole('button',{name:'View saved progress',exact:true}).click();
 const progress = page.locator('#pharmt-progress').filter({hasText:'1 of 1 confirmed'});
 await progress.waitFor();
 assert.ok((await progress.innerText()).includes('0 matched · 1 not matched'));
 results.push({control:'exact copies at new locations reopen the query and original saved progress'});
 await page.screenshot({path:base+'/workspace-project.png'});
}
async function reopenSessionAndProject(){
 const [beforeTags, afterTags, frame, camera, selection] = await cell([
  'ph = view.addons.pharmacophoremt',
  'ph.project.save("project.json", query_path="project-query.json", run_path="project-results.sqlite3")',
  'ph.models.open("project-query.json")',
  'view.active_selection.set([0, 2])',
  'view.selections.add("session-ligand", atom_indices=[0, 2])',
  'view.set_structure(1)',
  'view.camera.set_snapshot({"position": [1, 3, 38], "target": [1, 3, 0], "up": [0, 1, 0]})',
  'await view.save_session_async("visual-project.msv", timeout=15)',
  'before_tags = view.shapes.tags()',
  'receiver = mv.load_session("visual-project.msv")',
  'received = [receiver.shapes.tags(), receiver.current_structure_index, receiver.camera.get_snapshot(), receiver.active_selection.atom_indices]',
  'view.close()',
  'view = receiver',
  'view.set_panel_mode("addons", expanded=True)',
  'view.set_workspace_panel(workspace="pharmacophoremt", panel="pharmacophore")',
  'display(view)',
 ].join('\n'), '[before_tags, *received]');
 assert.deepEqual(beforeTags, afterTags);
 assert.ok(afterTags.length > 1 && afterTags.includes('unrelated-control'));
 assert.equal(frame,1);
 assert.deepEqual(selection,[0,2]);
 assert.ok(camera.position.every((value,index) => Math.abs(value - [1,3,38][index]) < 0.01));
 results.push({control:'async capture reopened the same frame, live camera, selection and shapes', frame, camera, selection});

 await page.locator('canvas').last().waitFor({state:'visible'});
 const afterMount = await cell('', '[view.active_selection.atom_indices, view.get_last_active_selection_event()]');
 results.push({control:'observed Viewer selection after mounting the restored widget', selection:afterMount[0], event:afterMount[1]});
 const addons = page.getByRole('button',{name:'Add-ons',exact:true}).last();
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').last().click();
 const panel = page.locator('.pharmt-panel').last();
 await openTask('Save and reopen a project', panel);
 await panel.locator('#pharmt-project-path').fill('project.json');
 await panel.getByLabel('Scene already contains the query overlay').check();
 const sceneExpr = '[view.shapes.tags(), view.current_structure_index, view.active_selection.atom_indices, view.selections.get("session-ligand").atom_indices]';
 const beforeProject = await cell('', sceneExpr);
 assert.deepEqual(beforeProject.slice(0,2),[afterTags,frame]);
 assert.deepEqual(beforeProject[3],selection);
 await panel.getByRole('button',{name:'Reopen project',exact:true}).click();
 await panel.locator('#pharmt-project-status').filter({hasText:'Reopened the query and saved run browser:project'}).waitFor();
 assert.match(await panel.locator('#pharmt-model option:checked').innerText(),/Original project query/);
 const retained = await cell('', sceneExpr);
 assert.deepEqual(retained,beforeProject);
 await openTask('Saved screening runs', panel);
 await panel.getByRole('button',{name:'View saved progress',exact:true}).click();
 const progress = panel.locator('#pharmt-progress').filter({hasText:'1 of 1 confirmed'});
 await progress.scrollIntoViewIfNeeded();
 await page.screenshot({path:base+'/session-and-project.png'});
 results.push({control:'reopening the project kept the saved shape tags and attached the verified model and run'});
}
async function reopenLinkedSession(managed=false){
 const tags = await cell([
  'view.addons.pharmacophoremt.models.open("project-query.json")',
  'await view.save_session_async("linked-scene.msv", timeout=15)',
 ].join('\n'), 'view.shapes.tags()');
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 await openTask('Save and reopen a project');
 const manifest = page.locator('#pharmt-project-path');
 const session = page.locator('#pharmt-project-session');
 const status = page.locator('#pharmt-project-status');
 const reopen = page.getByRole('button',{name:'Reopen project',exact:true});
 await manifest.fill('linked.json');
 await page.locator('#pharmt-project-query').fill('project-query.json');
 await page.locator('#pharmt-project-run').fill('project-results.sqlite3');
 await session.fill('linked-scene.msv');
 if (managed) await page.locator('#pharmt-project-overlay').selectOption({index:1});
 else await page.getByLabel('Scene already contains the query overlay').check();
 await page.getByRole('button',{name:'Save project manifest',exact:true}).click();
 await status.filter({hasText:'Saved project for run browser:project'}).waitFor();
 const prefix = base+'/notebooks/';
 fs.renameSync(prefix+'linked-scene.msv',prefix+'relocated-scene.msv');
 await session.fill('');
 await reopen.click();
 await status.filter({hasText:'Session · linked-scene.msv · missing'}).waitFor();
 assert.equal(await page.locator('.jp-Notebook canvas').count(),1);
 results.push({control:'missing session is diagnosed before preparing the linked project'});

 await session.fill('relocated-scene.msv');
 await reopen.click();
 await status.filter({hasText:'Choose where to show the verified project'}).waitFor();
 await page.getByRole('button',{name:'Show project below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const opened = await cell([
  'host = view.addons.manager.presentations',
  'record, = host.records()',
  'child = host.get(record["id"])',
  'project_report = child.addons.pharmacophoremt.project.last_report()',
 ].join('\n'), '[view.shapes.tags(), child.shapes.tags(), record["destination"], project_report["manifest"]["session"]["file"], project_report["status"]]');
 assert.deepEqual(opened,[tags,tags,'notebook','linked-scene.msv','restored']);
 results.push({control:'an exact relocated session and its bound project opened in a separate view', shapes:tags.length});
 if (managed) {
  const overlay = await cell([
   'child.set_panel_mode("addons", expanded=True)',
   'child.set_workspace_panel("pharmacophore", workspace="pharmacophoremt")',
  ].join('\n'), 'project_report["overlay_id"]');
  const result = page.locator('[data-molsysviewer-result]');
  await result.scrollIntoViewIfNeeded();
  const panel = result.locator('.pharmt-panel');
  if (!await panel.isVisible()) {
   await result.getByRole('button',{name:'Add-ons',exact:true}).click();
   await result.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
  }
  const selected = panel.locator('#pharmt-overlay');
  await selected.locator('option').filter({hasText:'Original project query'}).waitFor({state:'attached'});
  assert.equal(await selected.inputValue(),overlay);
  const hidden = '[row["tag"] for row in child.export_state()["shapes"] if row["hidden"]]';
  await panel.locator('#pharmt-overlay-site').fill('0');
  await panel.getByRole('button',{name:'Hide site',exact:true}).click();
  assert.deepEqual(await cell('',hidden),tags.filter(tag => tag.endsWith(':0')));
  await panel.getByRole('button',{name:'Hide',exact:true}).click();
  assert.deepEqual(await cell('',hidden),tags.filter(tag => tag !== 'unrelated-control'));
  await panel.getByRole('button',{name:'Show overlay',exact:true}).click();
  assert.deepEqual(await cell('',hidden),[]);
  await panel.getByRole('button',{name:'Remove overlay',exact:true}).click();
  assert.deepEqual(await cell('', '[view.shapes.tags(), child.shapes.tags()]'),[tags,['unrelated-control']]);
  results.push({control:'the opened overlay was hidden, shown and removed in its own panel'});
 }
 await page.screenshot({path:base+'/linked-session.png'});
}
async function inspectSavedWorkPages(){
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 await openTask('Saved screening runs');
 await page.locator('#pharmt-run').selectOption({index:1});
 await page.getByText('Browse saved work items',{exact:true}).click();
 const pageLabel = page.locator('#pharmt-work-page');
 const detail = page.locator('#pharmt-work-detail');
 const browse = page.getByRole('button',{name:'Browse work',exact:true});
 const inspect = page.getByRole('button',{name:'Inspect work item',exact:true});
 await browse.click();
 await pageLabel.filter({hasText:'Work items 1–20'}).waitFor();
 await page.getByRole('button',{name:'Next page',exact:true}).click();
 await pageLabel.filter({hasText:'Work items 21–23'}).waitFor();
 await inspect.click();
 await detail.filter({hasText:'pending · 0 started · 0 confirmed'}).waitFor();
 await page.getByRole('button',{name:'Previous page',exact:true}).click();
 await pageLabel.filter({hasText:'Work items 1–20'}).waitFor();
 results.push({control:'manifest-order pages preserve the pending work item on page two'});

 await page.locator('#pharmt-work-source').fill('shared');
 await page.locator('#pharmt-work-filter').selectOption('not_matched');
 await browse.click();
 await pageLabel.filter({hasText:'Work item 1'}).waitFor();
 await inspect.click();
 await detail.filter({hasText:'Score 0 · checked_pose_coverage@1'}).waitFor();
 assert.match(await detail.innerText(),/work:01/);
 await page.locator('#pharmt-work-filter').selectOption('failed');
 await browse.click();
 await pageLabel.filter({hasText:'Work item 1'}).waitFor();
 await inspect.click();
 await detail.filter({hasText:'fixture source unavailable'}).waitFor();
 assert.match(await detail.innerText(),/Unscored/);
 results.push({control:'exact source and status filters distinguish a confirmed zero from a native failure'});
 await page.getByLabel('Ranking criterion',{exact:true}).selectOption('checked_pose_coverage@1');
 await page.getByRole('button',{name:'Rank observed scores',exact:true}).click();
 await pageLabel.filter({hasText:'Showing 2 of 2 scored · checked_pose_coverage@1 · 1 failed · 20 pending'}).waitFor();
 const exportWork = page.getByRole('button',{name:'Download work recipe',exact:true});
 const recipe = await downloadRecipe(exportWork,'rank-recipe.json');
 assert.equal(recipe.operation,'rank');
 assert.deepEqual(recipe.options,{limit:20,score_method:'checked_pose_coverage@1'});
 await page.getByLabel('Work item',{exact:true}).selectOption('work:01');
 assert.equal(await exportWork.isVisible(),false);
 await inspect.click();
 await detail.filter({hasText:'Score 0 · checked_pose_coverage@1'}).waitFor();
 assert.equal(await page.getByLabel('Saved pose',{exact:true}).isVisible(),false);
 const scalar = await downloadRecipe(exportWork,'scalar-recipe.json');
 assert.equal(scalar.operation,'inspect');
 assert.equal(scalar.options.work_key,'work:01');
 const replayed = await cell([
  'with mv.View() as receiver:',
  '    report = receiver.addons.pharmacophoremt.recipes.replay_file("rank-recipe.json")',
 ].join('\n'), '[report["status"], [row["outcome"]["ranking_score"] for row in report["result"]["records"]]]');
 assert.deepEqual(replayed,['replayed',[1,0]]);
 await openTask('Replay a recipe');
 const replayButton = page.getByRole('button',{name:'Replay recipe',exact:true});
 const replayReport = page.locator('#pharmt-replay-report');
 await page.getByLabel('Recipe JSON',{exact:true}).setInputFiles(base+'/notebooks/rank-recipe.json');
 fs.renameSync(base+'/notebooks/saved-work.sqlite3',base+'/notebooks/moved-work.sqlite3');
 await replayButton.click();
 await replayReport.filter({hasText:'saved-work.sqlite3 · missing'}).waitFor();
 await page.getByText('Relocated files',{exact:true}).click();
 await page.locator('[data-replay-role="run"] input').fill('moved-work.sqlite3');
 await replayButton.click();
 await replayReport.filter({hasText:'2. work:01 · Score 0'}).waitFor();
 assert.match(await replayReport.innerText(),/20 pending/);
 results.push({control:'native ranking includes an observed zero and keeps failed and pending counts visible'});
 results.push({control:'the downloaded rank and scalar recipes retain their exact choices across independent workspaces'});
 results.push({control:'the panel diagnoses a missing run and replays its relocated bytes with the original zero and counts'});
 await page.screenshot({path:base+'/saved-work-pages.png'});
}

async function captureAndReplayMolecularSource(){
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 await openSource('review_build');
 await page.locator('#pharmt-selection').fill('all');
 await openTask('Replay options');
 await page.getByLabel('Save molecular snapshot',{exact:true}).fill('captured.h5msm');
 await page.getByRole('button',{name:'Review ligand query',exact:true}).click();
 await page.locator('#pharmt-result').filter({hasText:'Molecular snapshot · captured.h5msm'}).waitFor();
 await confirmReviewedAction();
 const recipe = await downloadRecipe(page.getByRole('button',{name:'Download source recipe',exact:true}),'source-recipe.json');
 assert.equal(recipe.operation,'from_ligand');
 assert.deepEqual(recipe.options.selection,[0,1,2]);
 fs.renameSync(base+'/notebooks/captured.h5msm',base+'/notebooks/exact-relocated.h5msm');
 await openTask('Replay a recipe');
 await page.getByLabel('Recipe JSON',{exact:true}).setInputFiles(base+'/notebooks/source-recipe.json');
 const replay = page.getByRole('button',{name:'Replay recipe',exact:true});
 const report = page.locator('#pharmt-replay-report');
 await replay.click();
 await report.filter({hasText:'captured.h5msm · missing'}).waitFor();
 await page.getByText('Relocated files',{exact:true}).click();
 await page.locator('[data-replay-role="source"] input').fill('exact-relocated.h5msm');
 await replay.click();
 await report.filter({hasText:'1 replayed models'}).waitFor();
 const before = await cell('', '[len(view.addons.pharmacophoremt._models), view.shapes.tags()]');
 assert.equal(before[0],1);
 await page.getByRole('button',{name:'Add and show replayed model',exact:true}).click();
 await page.locator('#pharmt-replay-status').filter({hasText:'Replayed model added to this view.'}).waitFor();
 const after = await cell('', '[len(view.addons.pharmacophoremt._models), view.shapes.tags()]');
 assert.equal(after[0],2);
 assert.ok(after[1].includes('unrelated-control'));
 results.push({control:'source recipe captures reviewed inputs, opens relocated H5MSM, and adds the replayed model only on request'});
 await page.screenshot({path:base+'/source-recipe.png'});
}

async function finishRankedPreparedRun(){
 await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await selectAddonOn(page);
 const panel = page.locator('.pharmt-panel');
 await openTask('Prepared library screening', panel);
 await panel.getByRole('button',{name:'Review plan',exact:true}).click();
 await panel.getByRole('button',{name:'Start or resume screening',exact:true}).click();
 await panel.locator('#pharmt-prepared-progress').filter({hasText:'2 matched · 0 not matched'}).waitFor();
 return panel;
}

async function inspectFloatingSavedRanking(){
 const panel = await finishRankedPreparedRun();
 await panel.locator('[data-action="inspect_prepared"]').click();
 await openTask('Saved screening runs', panel);
 await panel.getByText('Browse saved work items',{exact:true}).click();
 await panel.getByLabel('Ranking criterion',{exact:true}).selectOption('seeded_hit@1');
 const run = panel.locator('#pharmt-run');
 if (!await run.inputValue()) await run.selectOption({index:1});
 const openChart = panel.getByRole('button',{name:'Open floating score chart',exact:true});
 await openChart.click();
 await panel.locator('#pharmt-rank-plot-status').filter({hasText:'Score chart opened'}).waitFor();
 await cell('view.set_panel_mode("addons", expanded=False)', 'True');
 const chart = page.getByRole('region',{name:'Saved result scores',exact:true});
 const first = chart.getByRole('button',{name:'first · repeated:first · seeded_hit@1 1',exact:true});
 const second = chart.getByRole('button',{name:'second · repeated:second · seeded_hit@1 1',exact:true});
 const coords = 'puw.get_value(msm.get(host.get(record["id"]).molsys, coordinates=True), to_unit="nm").round(8).tolist()';
 const firstTitle = 'first · repeated:first · structure 0 · original';
 const secondTitle = 'second · repeated:second · structure 0 · original';
 await first.click();
 await page.locator('[data-molsysviewer-result]').filter({hasText:firstTitle}).locator('canvas').waitFor();
 const firstPose = await cell([
  'host = view.addons.manager.presentations',
  'record, = host.records()',
  'source_coords = puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="nm").tolist()',
  'source_index = view.current_structure_index',
 ].join('\n'), coords);
 assert.deepEqual(firstPose,[[[1,0,0],[2,0,0],[1,1,0]]]);
 await cell('host.close(record["id"])', 'len(host.records())');
 await first.focus();
 await first.press('ArrowRight');
 assert.equal(await second.evaluate(button => document.activeElement === button),true);
 await second.press('Enter');
 await page.locator('[data-molsysviewer-result]').filter({hasText:secondTitle}).locator('canvas').waitFor();
 const secondPose = await cell('record, = host.records()', coords);
 assert.deepEqual(secondPose,[[[2,1,3],[3,1,3],[2,2,3]]]);
 results.push({control:'The floating card opened each exact original pose from tied scores by pointer and keyboard.',firstPose,secondPose});

 const retired = await first.elementHandle();
 const replaced = await cell([
  'from shutil import copy2',
  'copy2("ranked-rigid/results.sqlite3", "standalone.sqlite3")',
  'standalone = ph.screening.inspect_saved("standalone.sqlite3")["attachment_id"]',
  'old_card, = view._result_plots._message()["cards"]',
  'new_card = ph.screening.plot_saved_work(standalone, score_method="seeded_hit@1")',
 ].join('\n'), 'old_card["id"] != new_card');
 assert.equal(replaced,true);
 await retired.waitForElementState('hidden');
 await retired.evaluate(button => button.click());
 await retired.dispose();
 await first.click();
 const status = chart.getByRole('status');
 await status.filter({hasText:'Score 1 · seeded_hit@1 · Original pose unavailable · No result-bound prepared snapshots'}).waitFor();
 assert.equal(await page.locator('[data-molsysviewer-result]').count(),1);
 await chart.getByRole('button',{name:'Close',exact:true}).click();
 await chart.waitFor({state:'detached'});
 const closed = await cell('', '[' + [
  'view._result_plots._message()["cards"]',
  '[row["title"] for row in host.records()]',
  'view.shapes.tags()',
  'view.current_structure_index == source_index',
  'puw.get_value(msm.get(view.molsys, coordinates=True), to_unit="nm").tolist() == source_coords',
 ].join(', ') + ']');
 assert.deepEqual(closed,[[],[secondTitle],['unrelated-control'],true,true]);
 results.push({control:'Replacing and closing the floating card retired its old interaction while preserving the source and the already presented pose. The standalone result retained its score and availability reason.'});
}

async function inspectFloatingReplayedRanking(){
 const panel = await finishRankedPreparedRun();
 const ready = await cell([
  'import json, sqlite3',
  'from contextlib import closing',
  'with mv.View() as producer:',
  '    producer_ph = producer.addons.pharmacophoremt',
  '    job = producer_ph.screening.attach_prepared("ranked-rigid")',
  '    attachment = producer_ph.screening.inspect_prepared(job)["attachment_id"]',
  '    rank_recipe, _ = producer_ph.recipes.capture_saved(attachment, "rank", options={"score_method": "seeded_hit@1"})',
  'Path("replay-ranking.json").write_text(json.dumps(rank_recipe))',
  'moved_run = Path("ranked-rigid").rename("moved-ranked-rigid") / "results.sqlite3"',
  'host = view.addons.manager.presentations',
  'source_structure = view.current_structure_index',
 ].join('\n'), '[moved_run.is_file(), len(ph._saved_runs)]');
 assert.deepEqual(ready,[true,0]);
 await openTask('Replay a recipe', panel);
 await panel.locator('#pharmt-replay-file').setInputFiles(base+'/notebooks/replay-ranking.json');
 await panel.getByText('Relocated files',{exact:true}).click();
 await panel.locator('[data-replay-role="run"] input').fill('moved-ranked-rigid/results.sqlite3');
 const replay = panel.getByRole('button',{name:'Replay recipe',exact:true});
 await replay.click();
 const report = panel.locator('#pharmt-replay-report');
 await report.filter({hasText:'results.sqlite3 · verified'}).waitFor();
 await panel.getByLabel('Pose opened from the replayed chart',{exact:true}).selectOption('fitted');
 const open = panel.getByRole('button',{name:'Open replayed floating score chart',exact:true});
 await open.click();
 await panel.locator('#pharmt-replayed-rank-plot-status').filter({hasText:'Score chart opened'}).waitFor();
 await cell('view.set_panel_mode("addons", expanded=False)', 'True');
 const chart = page.getByRole('region',{name:'Replayed result scores',exact:true});
 const first = chart.getByRole('button',{name:'first · repeated:first · seeded_hit@1 1',exact:true});
 const second = chart.getByRole('button',{name:'second · repeated:second · seeded_hit@1 1',exact:true});
 await first.focus();
 await first.press('ArrowRight');
 assert.equal(await second.evaluate(button => document.activeElement === button),true);
 await second.press('Enter');
 const title = 'second · repeated:second · structure 0 · fitted';
 await page.locator('[data-molsysviewer-result]').filter({hasText:title}).locator('canvas').waitFor();
 const opened = await cell([
  'record, = host.records()',
  'fitted_coords = puw.get_value(msm.get(host.get(record["id"]).molsys, coordinates=True), to_unit="nm").round(8).tolist()',
 ].join('\n'), '[record["title"], fitted_coords, len(ph._saved_runs)]');
 assert.deepEqual(opened,[title,[[[0,0,0],[1,0,0],[0,1,0]]],0]);
 results.push({control:'A ranking replay opened the exact saved fit from the moved prepared folder without attaching a run.',opened});

 assert.equal(await cell([
  'before = moved_run.read_bytes()',
  'with closing(sqlite3.connect(moved_run)) as connection:',
  '    connection.execute("VACUUM")',
 ].join('\n'), 'moved_run.read_bytes() != before'),true);
 await first.click();
 await chart.getByRole('status').filter({hasText:/differs from the recipe/}).waitFor();
 await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await selectAddonOn(page);
 if (!await replay.isVisible()) await openTask('Replay a recipe', panel);
 await replay.click();
 await report.filter({hasText:'results.sqlite3 · changed'}).waitFor();
 await chart.waitFor({state:'detached'});
 assert.equal(await open.isVisible(),false);
 const preserved = await cell('', '[len(ph._saved_runs), [item["title"] for item in host.records()], view.current_structure_index == source_structure, view.shapes.tags()]');
 assert.deepEqual(preserved,[0,[title],true,['unrelated-control']]);
 results.push({control:'Selection refused changed result bytes. A failed replay retired the old card and preserved the already opened pose and source scene.'});
}

async function inspectRankedSavedPose(){
 const addons = page.getByRole('button',{name:'Add-ons',exact:true});
 if (!await addons.isVisible()) await cell('view.set_panel_mode("addons", expanded=True)', 'True');
 await addons.click();
 await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
 const panel = page.locator('.pharmt-panel');
 await openTask('Prepared library screening', panel);
 await panel.getByRole('button',{name:'Review plan',exact:true}).click();
 await panel.getByRole('button',{name:'Start or resume screening',exact:true}).click();
 await panel.locator('#pharmt-prepared-progress').filter({hasText:'2 matched · 0 not matched'}).waitFor();
 await panel.locator('[data-action="inspect_prepared"]').click();
 await openTask('Saved screening runs', panel);
 const run = panel.locator('#pharmt-run');
 if (!await run.inputValue()) await run.selectOption({index:1});
 await panel.getByText('Browse saved work items',{exact:true}).click();
 await panel.getByLabel('Ranking criterion',{exact:true}).selectOption('seeded_hit@1');
 await panel.getByRole('button',{name:'Rank observed scores',exact:true}).click();
 await panel.locator('#pharmt-work-page').filter({hasText:'Showing 2 of 2 scored · seeded_hit@1'}).waitFor();
 const rankingRecipe = await downloadRecipe(panel.getByRole('button',{name:'Download work recipe',exact:true}),'ranking-recipe.json');
 assert.equal(rankingRecipe.operation,'rank');
 const items = panel.getByLabel('Work item',{exact:true});
 assert.match(await items.locator('option').nth(1).textContent(),/1\. Score 1 · first/);
 assert.match(await items.locator('option').nth(2).textContent(),/2\. Score 1 · second/);
 await panel.getByText('Inspect scores in a chart',{exact:true}).click();
 const chart = panel.getByRole('list',{name:'Ranked saved scores'});
 const first = chart.getByRole('button',{name:'Rank 1, score 1, work item first, occurrence repeated:first'});
 const second = chart.getByRole('button',{name:'Rank 2, score 1, work item second, occurrence repeated:second'});
 const detail = panel.locator('#pharmt-work-detail');
 await first.click();
 await detail.filter({hasText:'occurrence repeated:first'}).waitFor();
 await second.focus();
 await second.press('Enter');
 await detail.filter({hasText:'occurrence repeated:second'}).waitFor();
 assert.equal(await items.inputValue(),'second');
 assert.equal(await second.getAttribute('aria-current'),'true');
 assert.equal(await first.getAttribute('aria-current'),null);
 const poseGroup = panel.locator('#pharmt-saved-poses');
 await poseGroup.getByLabel('Saved pose',{exact:true}).selectOption('fitted');
 await poseGroup.getByRole('button',{name:'Prepare saved pose view',exact:true}).click();
 await poseGroup.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const opened = await cell([
  'host = view.addons.manager.presentations',
  'record, = host.records()',
  'child = host.get(record["id"])',
  'coords = puw.get_value(msm.get(child.molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[record["title"], record["destination"], coords.round(8).tolist(), view.shapes.tags(), len(child.shapes.tags())]');
 assert.deepEqual(opened,['second · repeated:second · structure 0 · fitted','notebook',[[[0,0,0],[1,0,0],[0,1,0]]],['unrelated-control'],3]);
 const recipe = await downloadRecipe(panel.getByRole('button',{name:'Download work recipe',exact:true}),'pose-recipe.json');
 assert.equal(recipe.operation,'poses');
 assert.deepEqual(recipe.options,{pose:'fitted',work_key:'second'});
 assert.match(recipe.prepared.snapshot.sha256,/^[a-f0-9]{64}$/);
 results.push({control:'pointer and keyboard selected distinct occurrences from tied chart scores and opened the second saved fit',opened});
 results.push({control:'the downloaded pose recipe includes the selected fitted occurrence and the prepared snapshot identity'});
 await page.screenshot({path:base+'/ranked-saved-pose.png'});

 await cell([
  'import json',
  'from shutil import copy2, copytree',
  'host.close(record["id"])',
  'copytree("ranked-rigid", "moved-ranked-rigid")',
  'copy2("ranked-rigid/results.sqlite3", "independent-results.sqlite3")',
  'left = ph.screening.inspect_prepared(prepared_id)["attachment_id"]',
  'right = ph.screening.inspect_saved("independent-results.sqlite3")["attachment_id"]',
  'mapping = [{"input_index": 11, "work_key": "first"}, {"input_index": 49, "work_key": "second"}]',
  'cohort = [{"input_index": 11, "label": 1}, {"input_index": 49, "label": 0}]',
  'arms = [dict(attachment_id=key, score_method="seeded_hit", input_mapping=mapping) for key in (left, right)]',
  'paired, _ = ph.recipes.capture_comparison(cohort, *arms)',
  'Path("prepared-comparison.json").write_text(json.dumps(paired))',
  'before_attachments = len(ph._saved_runs)',
 ].join('\n'), 'len(host.records())');
 await openTask('Replay a recipe', panel);
 await panel.locator('#pharmt-replay-file').setInputFiles(base+'/notebooks/ranking-recipe.json');
 await panel.getByText('Relocated files',{exact:true}).click();
 await panel.locator('[data-replay-role="run"] input').fill('moved-ranked-rigid/results.sqlite3');
 await panel.getByRole('button',{name:'Replay recipe',exact:true}).click();
 const replayedChart = panel.getByRole('list',{name:'Replayed ranked scores'});
 const replayedRankDetail = panel.locator('#pharmt-replayed-ranking-detail');
 const replayedFirst = replayedChart.getByRole('button',{name:'Rank 1, score 1, work item first, occurrence repeated:first'});
 const replayedSecond = replayedChart.getByRole('button',{name:'Rank 2, score 1, work item second, occurrence repeated:second'});
 await replayedSecond.click();
 await replayedRankDetail.filter({hasText:'occurrence repeated:second'}).waitFor();
 await replayedFirst.focus();
 await replayedFirst.press('Enter');
 await replayedRankDetail.filter({hasText:'occurrence repeated:first'}).waitFor();
 assert.equal(await replayedFirst.getAttribute('aria-current'),'true');
 assert.equal(await replayedSecond.getAttribute('aria-current'),null);
 assert.equal(await second.getAttribute('aria-current'),'true');
 const replayedRankPose = panel.locator('#pharmt-replay-poses');
 await replayedRankPose.getByLabel('Replayed pose',{exact:true}).selectOption('fitted');
 await replayedRankPose.getByRole('button',{name:'Prepare replayed pose view',exact:true}).click();
 await replayedRankPose.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const rankOpened = await cell([
  'rank_child, = host.records()',
  'coords = puw.get_value(msm.get(host.get(rank_child["id"]).molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[rank_child["title"], rank_child["destination"], coords.round(8).tolist(), len(ph._saved_runs) == before_attachments, view.shapes.tags()]');
 assert.deepEqual(rankOpened,['first · repeated:first · structure 0 · fitted','notebook',[[[0,0,0],[1,0,0],[0,1,0]]],true,['unrelated-control']]);
 const selectedRecipe = await downloadRecipe(panel.getByRole('button',{name:'Download selected work recipe',exact:true}),'selected-rank-pose.json');
 assert.deepEqual(selectedRecipe.options,{pose:'fitted',work_key:'first'});
 assert.equal(selectedRecipe.prepared.file,'moved-ranked-rigid');
 results.push({control:'a relocated ranking replay restored tied chart rows, selected an exact occurrence by keyboard and exported its fitted pose recipe',opened:rankOpened});
 await page.screenshot({path:base+'/replayed-ranked-pose.png'});
 await cell('host.close(rank_child["id"])','len(host.records())');

 await panel.locator('#pharmt-replay-file').setInputFiles(base+'/notebooks/prepared-comparison.json');
 if (await panel.locator('#pharmt-replay-paths').getAttribute('open') === null) {
  await panel.getByText('Relocated files',{exact:true}).click();
 }
 await panel.locator('[data-replay-role="baseline"] input').fill('moved-ranked-rigid/results.sqlite3');
 await panel.getByRole('button',{name:'Replay recipe',exact:true}).click();
 const replayedSamples = panel.locator('#pharmt-replayed-compared-samples');
 await replayedSamples.getByText('Inspect original samples',{exact:true}).click();
 await replayedSamples.getByRole('button',{name:'Inspect baseline evidence for input 49',exact:true}).click();
 const replayedPose = replayedSamples.locator('#pharmt-replayed-compared-poses');
 await replayedPose.getByLabel('Compared pose',{exact:true}).selectOption('fitted');
 await replayedPose.getByRole('button',{name:'Prepare compared pose view',exact:true}).click();
 await replayedPose.getByRole('button',{name:'Show below the notebook cell',exact:true}).click();
 await page.waitForFunction(() => document.querySelectorAll('.jp-Notebook canvas').length >= 2);
 const replayed = await cell([
  'replayed, = host.records()',
  'fitted = host.get(replayed["id"])',
  'coords = puw.get_value(msm.get(fitted.molsys, coordinates=True), to_unit="nm")',
 ].join('\n'), '[replayed["title"], replayed["destination"], coords.round(8).tolist(), len(ph._saved_runs) == before_attachments, view.shapes.tags()]');
 assert.deepEqual(replayed,['Baseline · input 49 · second · repeated:second · structure 0 · fitted','notebook',[[[0,0,0],[1,0,0],[0,1,0]]],true,['unrelated-control']]);
 results.push({control:'the replayed comparison opened the exact fit from a moved prepared folder in an independent notebook view',opened:replayed});
}
try{
 if (process.env.PHMT_BROWSER_SCENARIO === 'site_center_picking') await page.addInitScript(observeSiteCanvases);
 await page.goto(`http://127.0.0.1:${connection.port}/lab/workspaces/phmt-${Date.now()}/tree/${notebook}?token=${connection.token}`,{waitUntil:'domcontentloaded'});
 await page.locator('.jp-Notebook .jp-CodeCell').first().waitFor({timeout:60000});
 const newsNo=page.getByRole('button',{name:'No',exact:true});
 if(await newsNo.isVisible()) await newsNo.click();
 await page.locator('.jp-Notebook .jp-CodeCell .cm-content').first().click();
 await page.keyboard.press('Shift+Enter');
 await page.locator('canvas').first().waitFor({timeout:60000});
 if (!['workspace_session','workspace_linked_session','workspace_bound_overlay','saved_work_pages','ranked_saved_pose','floating_saved_ranking','floating_replayed_ranking','floating_loo_rounds','floating_retrospective','source_recipe','source_replacement','linked_frame_scores','portable_frame_scores','host_popups','eralpha_complex','binding_site','empty_canvas','model_comparison','studio_shape_history','site_center_picking','site_placement'].includes(process.env.PHMT_BROWSER_SCENARIO)) {
  const addonTab = page.getByRole('button',{name:'Add-ons',exact:true});
  if (process.env.PHMT_BROWSER_SCENARIO === 'cohort_validation' && !await addonTab.isVisible()) {
   await cell('view.set_panel_mode("addons", expanded=True)', 'True');
  }
  if (!await addonTab.isVisible()) {
   const hotspot = page.getByRole('button',{name:'Show canvas controls',exact:true});
   if (await hotspot.isVisible()) await hotspot.press('Enter');
   if (!await addonTab.isVisible()) {
    const mode = page.getByTitle('Panel mode (N / W)',{exact:true});
    await mode.waitFor({state:'visible'});
    if (!await addonTab.isVisible()) await mode.press('Enter');
   }
  }
  await addonTab.click();
  await page.locator('[data-molsysviewer-addon-workspace-tab=pharmacophoremt]').click();
  await page.locator('.pharmt-panel').waitFor({timeout:30000});
  await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.toLowerCase().includes('hydrophobicity'));
  assert.equal(await page.locator('.pharmt-row').count(),2);
  assert.equal(await page.locator('#pharmt-render').isEnabled(),true);
 }
 if (process.env.PHMT_BROWSER_SCENARIO === 'recoverable_screening') {
  await inspectRecoverableScreening();
 } else if (Object.hasOwn(preparedCases, process.env.PHMT_BROWSER_SCENARIO)) {
  await inspectPreparedRun(preparedCases[process.env.PHMT_BROWSER_SCENARIO]);
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'model_comparison') {
  await compareModels();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'saved_run_comparison') {
  await compareSavedRuns();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'cohort_validation') {
  await validateCohortAndPlot();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'floating_loo_rounds') {
  await inspectFloatingLeaveOneOut();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'floating_retrospective') {
  await inspectFloatingRetrospective();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'linked_frame_scores') {
  await inspectLinkedFrameScores();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'workspace_project') {
  await reopenWorkspaceProject();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'workspace_session') {
  await reopenSessionAndProject();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'workspace_linked_session') {
  await reopenLinkedSession();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'workspace_bound_overlay') {
  await reopenLinkedSession(true);
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'saved_work_pages') {
  await inspectSavedWorkPages();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'ranked_saved_pose') {
  await inspectRankedSavedPose();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'floating_saved_ranking') {
  await inspectFloatingSavedRanking();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'floating_replayed_ranking') {
  await inspectFloatingReplayedRanking();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'source_recipe') {
  await captureAndReplayMolecularSource();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'source_replacement') {
  await inspectSourceReplacement();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'portable_frame_scores') {
  await inspectPortableFrameScores();
  await inspectHostPopups();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'host_popups') {
  await inspectHostPopups();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'eralpha_complex') {
  await inspectEralphaComplex();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'binding_site') {
  await inspectBindingSiteAssociation();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'studio_shape_history') {
  await inspectStudioShapeHistory();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'site_center_picking') {
  await inspectPickedSiteCenters();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'site_placement') {
  await placeSitesOnWorkPlane();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'empty_canvas') {
  await inspectEmptyCanvas();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'consensus_pose') {
  await inspectConsensusAndPoses();
 } else if (process.env.PHMT_BROWSER_SCENARIO === 'workspace') {
 await openTask('Add a site');
 await page.locator('#pharmt-geometry').selectOption('disk');
 await page.locator('#pharmt-feature').selectOption('aromatic ring');
 await page.locator('#pharmt-name').fill('Manual disk');
 await page.locator('#pharmt-center').fill('2, 4, 6');
 await page.locator('#pharmt-direction').fill('0, 1, 0');
 await page.locator('[data-action="add_site"]').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-work-status')?.textContent?.includes('disk outline'));
 const authored=await cell('',"[(r['profile'], r['layer'].tag) for overlay in view.addons.pharmacophoremt._overlays.values() for r in overlay['records']]");
 assert.equal(authored.length,1);
 assert.equal(authored[0][0],'disk outline');
 await page.locator('[data-action="inspect_model"]').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-sites')?.textContent?.includes('aromatic ring'));
 await page.locator('canvas').first().screenshot({path:base+'/manual-disk.png'});
 results.push({control:'manual disk projects an oriented ring from Studio',authored});
  const models=await cell('from pharmacophoremt.io import as_json\nview_phmt = view.addons.pharmacophoremt',
   "[as_json(model), view.molsys is not None]");
  const saved={name:'cached-query.json',mimeType:'application/json',buffer:Buffer.from(models[0])};
  for(let i=0;i<2;i++){
   await page.locator('#pharmt-work-status').evaluate(status=>{status.textContent='';});
   await page.locator('#pharmt-file').setInputFiles(saved);
   await page.waitForFunction(()=>document.querySelector('#pharmt-work-status')?.textContent?.includes('sphere'));
  }
  const opened=await cell('',"[len(view_phmt._models), len(view.shapes.tags()), view.shapes.contains('unrelated-control')]");
  assert.deepEqual(opened,[2,4,true]);
  if(models[1]){
   await openSource('review_build');
   await page.locator('#pharmt-selection').fill('all');
   await page.locator('[data-action="review_build"]').click();
   await page.locator('[data-action="confirm_source"]').waitFor();
   await page.waitForFunction(()=>!document.querySelector('[data-action="confirm_source"]').disabled);
   await page.locator('[data-action="confirm_source"]').click();
   await page.waitForFunction(()=>document.querySelector('#pharmt-result')?.textContent?.includes('Query with'));
   await openSource('review_evaluate');
   await page.locator('#pharmt-selection').fill('all');
   await page.locator('[data-action="review_evaluate"]').click();
   await page.waitForFunction(()=>!document.querySelector('[data-action="confirm_source"]').disabled);
   await page.locator('[data-action="confirm_source"]').click();
   await page.waitForFunction(()=>document.querySelector('#pharmt-result')?.textContent?.startsWith('matched'));
   results.push({control:'build and evaluate against the visible source'});
  }
  results.push({control:'opening native JSON twice preserves caller shapes',opened});
  await toggle();
  await page.locator('.pharmt-panel').waitFor({state:'hidden'});
  await page.locator('canvas').first().screenshot({path:base+'/workspace-canvas.png'});
 } else {
 results.push({control:'initial summary',summary:await page.locator('#pharmt-summary').innerText()});
 await toggle();
 await cell('view.camera.reset()', stateExpr);
 await page.getByText('Switching to workspace: PharmacophoreMT',{exact:true}).waitFor({state:'hidden'});
 await page.locator('canvas').first().screenshot({path:base+'/baseline-canvas.png'});
 await toggle();
 await page.locator('#pharmt-render').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent==='Rendered.');
 await page.screenshot({path:base+'/rendered-panel.png',fullPage:true});
 const first=await cell('',stateExpr);
 assert.deepEqual(first.tags.sort(),['pharmt-site:0','pharmt-site:1','unrelated-control']);
 assert.equal(first.events.filter((x)=>x.event==='panel_render_pharmacophore').length,1);
 results.push({control:'first render',...first});
 await toggle();
 await cell('view.camera.reset()', stateExpr);
 await page.getByText('Switching to workspace: PharmacophoreMT',{exact:true}).waitFor({state:'hidden'});
 await page.locator('canvas').first().screenshot({path:base+'/rendered-canvas.png'});
 await toggle();
 await page.locator('#pharmt-render').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent==='Rendered.');
 const repeated=await cell('',stateExpr);
 assert.equal(repeated.tags.length,3);
 assert.equal(repeated.events.filter((x)=>x.event==='panel_render_pharmacophore').length,2);
 results.push({control:'repeated render replaces own shapes',...repeated});
 // Retain detached buttons only to check teardown; host navigation remains visible.
 await page.evaluate(()=>{window.phmtDetachedControls=[document.querySelector('#pharmt-render'),document.querySelector('#pharmt-clear')];});
 await remount();
 await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.toLowerCase().includes('hydrophobicity'));
 assert.equal(await page.locator('.pharmt-panel').count(),1);
 await page.evaluate(()=>{
  for(const button of window.phmtDetachedControls){
   if(button.isConnected) throw new Error('Previous panel was not detached');
   button.click();
  }
  delete window.phmtDetachedControls;
 });
 const detached=await cell('',stateExpr);
 assert.deepEqual(detached.events,repeated.events);
 assert.deepEqual(detached.tags,repeated.tags);
 results.push({control:'detached controls cannot dispatch actions',...detached});
 await page.locator('#pharmt-clear').click();
 const cleared=await cell('',stateExpr);
 assert.deepEqual(cleared.tags,['unrelated-control']);
 assert.deepEqual(cleared.owned,[]);
 results.push({control:'remount and clear preserve unrelated shape',...cleared});
 await toggle();
 await cell('view.camera.reset()', stateExpr);
 await page.getByText('Switching to workspace: PharmacophoreMT',{exact:true}).waitFor({state:'hidden'});
 await page.locator('canvas').first().screenshot({path:base+'/cleared-canvas.png'});
 await toggle();
 await page.locator('#pharmt-render').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent==='Rendered.');
 await cell('from pharmacophoremt import pyunitwizard as puw\noriginal_radius = model.interaction_sites[0].radius\nmodel.interaction_sites[0].shape.radius = puw.quantity(0, "nm")',stateExpr);
 await page.locator('#pharmt-render').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent?.includes('positive length'));
 const invalidError=await page.locator('#pharmt-status').innerText();
 const invalid=await cell('',stateExpr);
 assert.equal(invalid.tags.length,3);
 assert.equal(invalid.owned.length,2);
 results.push({control:'invalid radius rejected and error visible',error:invalidError,...invalid});
 await page.screenshot({path:base+'/invalid-input.png',fullPage:true});
 await cell('model.interaction_sites[0].shape.radius = original_radius\noriginal_clear = view.shapes.clear\ndef reject_clear(*args, **kwargs):\n    raise RuntimeError("controlled provider clear failure")\nview.shapes.clear = reject_clear',stateExpr);
 await page.locator('#pharmt-clear').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent?.includes('controlled provider clear failure'));
 const providerClearError=await page.locator('#pharmt-status').innerText();
 const failedClear=await cell('',stateExpr);
 assert.equal(failedClear.owned.length,2);
 assert.equal(failedClear.tags.length,3);
 results.push({control:'provider clear failure is visible and retryable',error:providerClearError,...failedClear});
 await cell('runtime.pharmacophore = Pharmacophore()',stateExpr);
 await remount();
 await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.includes('No interaction sites.'));
 await page.locator('#pharmt-clear').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent?.includes('controlled provider clear failure'));
 const emptyFailureSummary=await page.locator('#pharmt-summary').innerText();
 const emptyFailureError=await page.locator('#pharmt-status').innerText();
 assert.equal(emptyFailureSummary,'No interaction sites.');
 assert.equal(await page.locator('#pharmt-render').isDisabled(),true);
 const emptyClearFailure=await cell('',stateExpr);
 assert.equal(emptyClearFailure.owned.length,2);
 results.push({control:'clear failure preserves empty model feedback',summary:emptyFailureSummary,error:emptyFailureError,...emptyClearFailure});
 await cell('runtime.pharmacophore = model\nview.shapes.clear = original_clear',stateExpr);
 await remount();
 await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.toLowerCase().includes('hydrophobicity'));
 await page.locator('#pharmt-clear').click();
 const retry=await cell('',stateExpr);
 assert.deepEqual(retry.tags,['unrelated-control']);
 assert.deepEqual(retry.owned,[]);
 results.push({control:'clear retry succeeds',...retry});
 await cell('runtime.pharmacophore = Pharmacophore()',stateExpr);
 await remount();
 await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.includes('No interaction sites.'));
 assert.equal(await page.locator('#pharmt-render').isDisabled(),true);
 results.push({control:'empty cached model disables render',summary:await page.locator('#pharmt-summary').innerText()});
 await page.screenshot({path:base+'/empty-model.png',fullPage:true});
 await cell('runtime.pharmacophore = None',stateExpr);
 await remount();
 await page.locator('#pharmt-attached').waitFor({state:'hidden'});
 assert.equal(await page.locator('#pharmt-render').isDisabled(),true);
 results.push({control:'absent model is distinguished from an attached empty model',summary:await page.locator('#pharmt-model-empty').innerText()});
 await cell('runtime.pharmacophore = object()',stateExpr);
 await remount();
 await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.includes('Unable to read pharmacophore.'));
 assert.equal(await page.locator('#pharmt-render').isDisabled(),true);
 assert.ok((await page.locator('#pharmt-status').innerText()).startsWith('Error: '));
 results.push({control:'unreadable model preserves error feedback',summary:await page.locator('#pharmt-summary').innerText(),error:await page.locator('#pharmt-status').innerText()});
 await page.screenshot({path:base+'/unreadable-model.png',fullPage:true});
 await page.locator('#pharmt-clear').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent?.startsWith('Error: '));
 assert.equal(await page.locator('#pharmt-summary').innerText(),'Unable to read pharmacophore.');
 results.push({control:'successful clear preserves payload read error',summary:await page.locator('#pharmt-summary').innerText(),error:await page.locator('#pharmt-status').innerText()});
 await cell('runtime.pharmacophore = model',stateExpr);
 await remount();
 await page.waitForFunction(()=>document.querySelector('#pharmt-summary')?.textContent?.toLowerCase().includes('hydrophobicity'));
 await page.locator('#pharmt-render').click();
 await page.waitForFunction(()=>document.querySelector('#pharmt-status')?.textContent==='Rendered.');

 const disabled=await cell('view.addons.disable("pharmacophoremt")',stateExpr);
 assert.deepEqual(disabled.tags,['unrelated-control']);
 assert.deepEqual(disabled.owned,[]);
 results.push({control:'disable clears own shapes',...disabled});
 }
 assert.ok(!consoleMessages.some(m=>m.type==='warning' && m.text.includes('Deprecation Warning for molsysviewer_pharmacophoremt')));
 assert.deepEqual(errors,[]);
 fs.writeFileSync(base+'/live-controls.json',JSON.stringify({status:'passed',browser:browser.version(),results,errors,pageErrorDetails,consoleMessages},null,2));
 console.log(JSON.stringify({status:'passed',controls:results.length,browser:browser.version(),errors}));
}catch(error){
 await page.screenshot({path:base+'/controls-failure.png',fullPage:true});
 fs.writeFileSync(base+'/live-controls.json',JSON.stringify({status:'failed',error:String(error),results,errors,pageErrorDetails,consoleMessages,text:await page.locator('body').innerText()},null,2));
 throw error;
}finally{await browser.close();}
