// Run with node --test n8n/mentions.test.mjs. No connections or credentials needed.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const workflow = JSON.parse(readFileSync(new URL('youtube-mentions.json', import.meta.url)));
const nodes = Object.fromEntries(workflow.nodes.map(node => [node.name, node]));
const params = name => nodes[name].parameters;
const runId = 'abc123def456ghi78';
const dataset = 'abcdef12345678901';
const watch = { mode: 'watch', sheetId: 's'.repeat(44), channels: ['@creator'], keywords: ['red fox'], memory: 'fox' };

function execute(code, input = [], context = {}) {
  const values = rows => ({ first: () => rows[0], all: () => rows });
  return Function('$input', '$', '$execution', code)(
    values(input), name => values([{ json: context[name] }]), { id: '123' }
  );
}
function plan(values) {
  let code = params('Settings').jsCode;
  for (const [k,v] of Object.entries(values)) {
    code = code.replace(new RegExp('const ' + k + ' = .*;'), () => 'const ' + k + ' = ' + JSON.stringify(v) + ';');
  }
  const settings = execute(code)[0].json;
  const valueRanges = ['Save run ID', 'Save mentions'].map(name => ({
    values: [params(name).columns.schema.map(s => s.id)]
  }));
  return execute(params('Plan').jsCode, [{ json: { statusCode: 200, body: { valueRanges } } }], { Settings: settings })[0].json;
}
function step(name, data, context = {}) {
  return execute(params(name).jsCode, [{ json: data }], context)[0].json;
}

test('explicit opt-in, one capped start, read-only recovery', () => {
  assert.equal(workflow.active, false);
  assert.throws(() => plan({}));
  for (const invalid of [{mode:'recover'}, {recoverRunId:runId}, {maxUsd:0}, {maxUsd:'0.01'}, {maxUsd:2},
    {keywords:[' ']}, {channels:['https://youtu.be/dQw4w9WgXcQ']}, {memory:''}, {depth:11}]) {
    assert.throws(() => plan({...watch, ...invalid}));
  }
  const cfg = plan(watch);
  assert.deepEqual(cfg.input, { videos:[], channels:watch.channels, keywords:watch.keywords, keywordContext:true,
    maxVideosPerSource:3, onlyNew:true, memory:'fox', reuseDays:7, speechToText:false, markdown:false });
  const posts = workflow.nodes.filter(n => n.parameters.method === 'POST');
  assert.equal(posts.length, 1);
  assert.equal(posts[0].retryOnFail, false);
  const url = new URL(posts[0].parameters.url.slice(1).replace('{{ $json.cap }}', cfg.cap));
  assert.equal(url.searchParams.get('build'), '0.1.58');
  assert.equal(url.searchParams.get('memory'), '256');
  assert.equal(url.searchParams.get('maxTotalChargeUsd'), '0.02000');
  assert.equal(url.searchParams.get('restartOnError'), 'false');
  assert.equal(workflow.connections['New watch?'].main[1][0].node, 'Receipt');
  const recovery = plan({...watch, mode:'recover', recoverRunId:runId});
  assert.equal(step('Receipt', {}, {Plan:recovery}).runId, runId);
  assert.equal(step('Receipt', {error:'failed'}, {Plan:cfg}).state, 'start unconfirmed');
});

function report(rows, msg, status = 'SUCCEEDED') {
  const receipt = step('Receipt', {body:{data:{id:runId}}}, {Plan:plan(watch)});
  const run = step('Run status', {statusCode:200, body:{data:{id:runId,actId:'S6eODdgHDMJhAIxeh',
    defaultDatasetId:dataset,status,statusMessage:msg}}}, {Receipt:receipt});
  return step('Report', {statusCode:200, body:rows}, {'Run status':run});
}
const video = {videoId:'ABCDEFGHIJK', title:'\t=1+1', channel:'@evil', keywordMentions:[], keywordMentionCount:0};
const note = '1 transcript, 0 videos without.';
test('keep served matches at a spending cutoff and upsert the same key on a cached repeat', () => {
  const row = {...video, keywordMentionCount:1,
    keywordMentions:[{keyword:'red fox', text:'Red fox', start:0, end:2}]};
  const cutoff = ' Stopped at the spending limit.';
  const first = report([row], note + cutoff);
  assert.equal(first.log.state, 'incomplete');
  assert.equal(first.matches.length, 1);
  assert.equal(report([], '0 transcripts, 0 videos without.' + cutoff).log.state, 'incomplete');
  const repeat = report([{...row, cached:true}], '1 transcript (1 from earlier runs, free), 0 videos without.');
  assert.equal(repeat.log.state, 'matches');
  assert.equal(repeat.matches[0].key, first.matches[0].key);
});
test('distinguish quiet, no hits, incomplete, read errors and pending runs', () => {
  assert.equal(report([], '0 transcripts, 0 videos without.').log.state, 'quiet');
  assert.equal(report([video], note).log.state, 'no matches');
  assert.equal(report([video], note + ' Stopped at the spending limit.').log.state, 'incomplete');
  assert.equal(report([], note).log.state, 'incomplete');
  assert.equal(report([{error:'No captions'}], '0 transcripts, 1 video without.').log.state, 'incomplete');
  assert.equal(report(null, note).log.state, 'read failed');
  assert.equal(report([], '', 'RUNNING').log.state, 'pending');
  assert.equal(report([], '', 'ABORTED').log.state, 'failed');
});
test('upsert by exact phrase and unrounded time, guard cells and link, flag write errors', () => {
  const hit = {keyword:'red fox', text:'Red fox', before:'\n+1', after:'=1', start:2.1, end:3, link:'javascript:bad'};
  const row = {...video,keywordMentionsTruncated:true,keywordMentionCount:4,
    keywordMentions:[hit,hit,{...hit,keyword:'fox'},{...hit,start:2.3}]};
  const data = report([row], note);
  assert.equal(data.log.state, 'incomplete');
  assert.equal(data.matches.length, 3);
  assert.equal(new Set([...data.matches,...report([row],note).matches].map(r=>r.key)).size, 3);
  const first = data.matches[0];
  for (const k of ['title','channel','before','after']) assert.ok(first[k].startsWith("'"));
  assert.equal(first.link,'https://www.youtube.com/watch?v=ABCDEFGHIJK&t=2s');
  for (const name of ['Save mentions','Save run ID','Save outcome']) {
    assert.equal(params(name).operation,'appendOrUpdate');
    assert.equal(params(name).options.cellFormat,'RAW');
    assert.deepEqual(params(name).columns.matchingColumns,[name==='Save mentions'?'key':'runId']);
  }
  const saved = execute(params('One row per mention').jsCode,[{json:data}]);
  const close = () => execute(params('Close log').jsCode,saved,{Report:data})[0].json;
  assert.equal(close().state,'incomplete');
  saved[0].error = new Error('test');
  assert.equal(close().state,'write failed');
});
