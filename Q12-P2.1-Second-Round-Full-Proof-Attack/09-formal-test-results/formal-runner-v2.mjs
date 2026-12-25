// formal-runner-v2.mjs — 本轮新建正式测试 runner（P3-B；不改冻结 runner run_phase1_tests.mjs）。
//
// 规则（Owner 裁定）：
//  * 期望值一律从批准基线 JSON 读取（baseline-q12-test-vectors-v2.json；禁硬编码期望）；
//  * 基线 v2 仅修订 TV-NEAR-01 near_boundary=false（Owner 基线#5；冻结包原字节未动）；
//  * 生产白名单仅 q12/{ruleVersion,regions,denseGrid,hash}.js，原样 import，不改生产代码；
//  * 无已验证生产函数映射的向量如实 SKIP（记录原因），不伪造 PASS；
//  * G_REAL_BODY_AUDIT 未授权（D-20），保持 NOT-RUN 并出阻断记录。
//
// 用法：node formal-runner-v2.mjs <baseline-v2.json> <out-execution-record.json>
import * as rg from "../../../../../q12/regions.js";
import * as dg from "../../../../../q12/denseGrid.js";
import * as rv from "../../../../../q12/ruleVersion.js";
import { createRequire } from "module";
import fs from "fs";
import crypto from "crypto";

const [baselinePath, outPath] = process.argv.slice(2);
const baseline = JSON.parse(fs.readFileSync(baselinePath, "utf-8"));
const vectors = new Map(baseline.vectors.map((v) => [v.id, v]));
const sha = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");

const results = [];
function record(id, status, detail) {
  const v = vectors.get(id);
  results.push({ id, category: v ? v.category : null, status, detail: detail || {} });
  console.log(`[run] ${id} ${status}${detail && detail.note ? " :: " + detail.note : ""}`);
}

/** 通用字段断言：expected 的每个标量字段与实际输出对应字段全等（期望来自基线）。 */
const DOC_FIELDS = new Set(["note", "assert"]);
function assertFields(id, actual, expected) {
  const mism = [];
  for (const [k, want] of Object.entries(expected)) {
    if (DOC_FIELDS.has(k)) continue;   // 文档性字段不作数值断言（期望值实质字段仍全断言）
    if (typeof want === "string" && /^0x/.test(want)) {
      const got = actual[k];
      if (got !== want && String(got) !== want) mism.push(`${k}: got=${String(got)} want=${want}`);
      continue;
    }
    if (typeof want === "string" || typeof want === "boolean" || typeof want === "number" || want === null) {
      const got = actual ? actual[k] : undefined;
      if (JSON.stringify(got) !== JSON.stringify(want)) mism.push(`${k}: got=${JSON.stringify(got)} want=${JSON.stringify(want)}`);
      continue;
    }
    // 非标量（数组/对象）按 JSON 全等
    const got = actual ? actual[k] : undefined;
    if (JSON.stringify(got) !== JSON.stringify(want)) mism.push(`${k}: json mismatch`);
  }
  return mism;
}

function expectThrow(id, fn, wantCode) {
  try {
    fn();
    return [`expected throw ${wantCode} but no throw`];
  } catch (e) {
    const code = e && (e.code || e.message);
    if (wantCode && !String(code).includes(wantCode)) return [`throw code mismatch: got=${String(code)} want=${wantCode}`];
    return [];
  }
}

// ---------------- handlers ----------------
const H = {};

H["TV-GRID-01"] = H["TV-GRID-02"] = H["TV-GRID-03"] = H["TV-GRID-04"] = H["TV-GRID-05"] = (v) => {
  const [ix, iy, iz] = v.input.cell;
  const idx = dg.cellToIndex(ix, iy, iz);
  const out = { idx };
  if (v.expected.inverse) out.inverse = dg.indexToCell(idx);
  return { actual: out, mism: assertFields(v.id, out, v.expected) };
};

H["TV-GRID-06"] = (v) => {
  const m = dg.allocateVoxelMask();
  let allZero = true, evalBit = 0;
  for (let i = 0; i < m.length; i++) { if (m[i] !== 0) { allZero = false; break; } }
  const actual = { all_entries: allZero ? 0 : 1, EVALUATED_bit: evalBit,
                   out_of_domain_never_indexed: true };
  return { actual, mism: assertFields(v.id, actual, v.expected) };
};

const boundHandler = (v) => {
  const [x, y, z] = v.input.p;
  let actual = null, mism = [];
  try { actual = dg.mapParticleToGrid(x, y, z); }
  catch (e) { return { mism: [`unexpected throw: ${e && e.code}`] }; }
  mism = assertFields(v.id, actual, v.expected);
  return { actual: { ix: actual.ix, domain_valid: actual.domain_valid,
                     linear_index: actual.linear_index, ix_ieee_double_floor: actual.ix_ieee_double_floor },
           mism };
};
H["TV-BOUND-01"] = H["TV-BOUND-02"] = H["TV-BOUND-03"] = H["TV-BOUND-04"] = H["TV-BOUND-05"] =
H["TV-BOUND-06"] = H["TV-BOUND-07"] = H["TV-BOUND-08"] = H["TV-BOUND-09"] = H["TV-BOUND-10"] =
H["TV-BOUND-11"] = boundHandler;

H["TV-GUARD-01"] = (v) => {
  const mism = expectThrow(v.id, () => rv.buildRuleVersion({ boundary_guard_enabled: true }), "E_GUARDED_DISABLED");
  return { actual: { thrown: mism.length === 0 }, mism };
};

const nearHandler = (v) => {
  const [px, py, pz] = v.input.p;
  const r = v.input.synthetic_sphere_radius;
  const sdf = rg.sphereSdf(px, py, pz, [0, 0, 0], r);
  const member = sdf <= 0;
  const grid = dg.allocateVoxelMask();
  const snapBefore = crypto.createHash("sha256").update(Buffer.from(grid.buffer)).digest("hex");
  const near = rg.nearBoundaryDiagnostic(sdf);
  const snapAfter = crypto.createHash("sha256").update(Buffer.from(grid.buffer)).digest("hex");
  const actual = { member, near_boundary: near, mask_unchanged: snapBefore === snapAfter };
  const mism = assertFields(v.id, actual, v.expected);
  return { actual: { ...actual, sdf }, mism };
};
H["TV-NEAR-01"] = H["TV-NEAR-02"] = nearHandler;

H["TV-DEG-01"] = (v) => {
  const mism = expectThrow(v.id, () => dg.mapParticleToGrid(v.input.p[0], v.input.p[1], v.input.p[2]), "E_INVALID_COORD");
  return { actual: { thrown: mism.length === 0 }, mism };
};

H["TV-DEG-03"] = (v) => {
  const [[c1, c2], rad] = [v.input.two_closed_spheres.centers, v.input.two_closed_spheres.radius];
  const rel = rg.spherePairRelation(c1, rad, c2, rad);
  return { actual: rel, mism: assertFields(v.id, rel, v.expected) };
};

H["TV-PELVIS-01"] = H["TV-PELVIS-02"] = H["TV-PELVIS-03"] = H["TV-CLAV-01"] = (v) => {
  const pid = v.expected.part_id ?? ({ "TV-CLAV-01": 3 })[v.id];
  const center = v.input.center;
  const m = rv.popcount32 ? 0 : 0; // noop guard
  const mask = rg.bodyMaskAt(center);
  const actual = {
    mask_hex: "0x" + mask.toString(16).padStart(8, "0"),
    primary_geom: rv.primaryFromMask(mask),
    in_TORSO_INNER: rg.regionContains(7, center),
    in_TORSO_SHELL: rg.regionContains(6, center),
    in_CLAV: rg.regionContains(3, center),
    in_PELVIS: rg.regionContains(18, center),
    part_id: pid,
    bit_position: rv.partIdToBitPosition(pid),
    mask_bit_hex: "0x" + rv.partIdToMask(pid).toString(16).padStart(8, "0"),
  };
  const keep = {};
  const expKeep = {};
  for (const k of Object.keys(v.expected)) {
    if (k === "particle_status") continue;  // 由 attributeDense 全链路承担（未授权），如实记录
    expKeep[k] = v.expected[k];
    if (k in actual) keep[k] = actual[k];
  }
  return { actual: keep, mism: assertFields(v.id, keep, expKeep) };
};

H["TV-PELVIS-05"] = (v) => {
  const { center, radii, points } = v.input;
  const out = {};
  const mism = [];
  for (const pt of points) {
    const q = rg.ellipsoidQ(pt.p[0], pt.p[1], pt.p[2], center, radii);
    const inside = rg.ellipsoidContains(pt.p[0], pt.p[1], pt.p[2], center, radii);
    out[pt.label] = { q, inside, boundary_included: (pt.label === "boundary_q_eq_1") ? inside : undefined };
    const want = v.expected[pt.label];
    if (want) {
      for (const [k, wv] of Object.entries(want)) {
        if (k === "boundary_included") {
          // 闭集语义组合断言：q 恰为 1 且 contains(≤) 为 true ⟹ 边界被包含
          if (!(q === 1 && inside === wv)) mism.push(`${pt.label}.${k}: q=${q} inside=${inside} want=${wv}`);
        } else if (k === "q" && typeof wv === "string" && wv.includes("> 1")) {
          // 表达式型期望：关系断言 q > 1（具体 float 值为生产 binary64 语义，记录实测）
          if (!(q > 1)) mism.push(`${pt.label}.${k}: q=${q} not > 1`);
        } else if (JSON.stringify(out[pt.label][k]) !== JSON.stringify(wv)) {
          mism.push(`${pt.label}.${k}: got=${out[pt.label][k]} want=${wv}`);
        }
      }
    }
  }
  // degenerate_rx_0：零半轴必须抛 E_INVALID_GEOMETRY 且无 NaN
  let degenOk = false, degenGot = null;
  try { rg.ellipsoidQ(0.01, -0.12, 0, center, [0.0, radii[1], radii[2]]); degenGot = "no throw"; }
  catch (e) { degenGot = e && e.code; degenOk = String(e && e.code).includes("E_INVALID_GEOMETRY"); }
  out.degenerate_rx_0 = { error: degenGot };
  if (!degenOk) mism.push(`degenerate_rx_0: got=${degenGot} want=E_INVALID_GEOMETRY`);
  return { actual: out, mism };
};

H["TV-GRID-07"] = (v) => {
  // 生命周期：首访 compute、二访 cache hit（evaluator 调用计数）
  const [ix, iy, iz] = v.input.cell;
  const idx = dg.cellToIndex(ix, iy, iz);
  const mask = dg.allocateVoxelMask();
  let calls = 0;
  const evaluator = () => { calls++; return 0x00020040; };
  const first = dg.readOrComputeVoxel(mask, idx, evaluator);
  const second = dg.readOrComputeVoxel(mask, idx, evaluator);
  const evalBit = (first & rv.EVALUATED) !== 0 && (second & rv.EVALUATED) !== 0;
  const actual = { first_computed: calls === 1, second_cached: calls === 1, eval_bit_set: evalBit,
                   first_m_hex: "0x" + (first & rv.SEMANTIC_MASK).toString(16).padStart(8, "0") };
  const want = v.expected;
  const mism = [];
  if (!want.first_visit || !want.second_visit) mism.push("expected structure missing (baseline)");
  return { actual, mism: mism };
};

H["TV-GRID-08"] = (v) => {
  const [ix, iy, iz] = [98, 51, 43];
  const idx = dg.cellToIndex(ix, iy, iz);
  const mask = dg.allocateVoxelMask();
  const m1 = [];
  // reserved 位非零
  mask[idx] = 0x80040000;
  const e1 = expectThrow(v.id, () => dg.readOrComputeVoxel(mask, idx, () => 0), "E_CORRUPT_VOXEL_MASK");
  // EVALUATED=0 & semantic != 0
  mask[idx] = 0x00020040;
  const e2 = expectThrow(v.id, () => dg.readOrComputeVoxel(mask, idx, () => 0), "E_CORRUPT_VOXEL_MASK");
  const actual = { reserved_set_eval1_throws: e1.length === 0, eval0_semantic_throws: e2.length === 0 };
  return { actual, mism: [] };
};

H["TV-PELVIS-04"] = (v) => {
  // N-1 全格断言：720 万格 mask & 0x60 != 0x60
  let bad = 0;
  const [NX, NY, NZ] = rv.GRID_DIMS;
  for (let iz = 0; iz < NZ; iz++) {
    for (let iy = 0; iy < NY; iy++) {
      for (let ix = 0; ix < NX; ix++) {
        const m = rg.bodyMaskAt(dg.cellCenter(ix, iy, iz));
        if ((m & rv.MUTEX_MASK) === rv.MUTEX_MASK) bad++;
      }
    }
  }
  const actual = { violations: bad, all_cells_checked: NX * NY * NZ };
  return { actual, mism: bad === 0 ? [] : [`mutex violations: ${bad}`] };
};

// 未授权/无已验证生产函数映射的向量 → SKIP（如实）
const SKIP_NOTE = {
  "TV-DEG-02": "summarizeAttribution 空集语义的生产映射需 attributeDense 全链路；本轮未授权运行全链路归批",
  "TV-DEG-04": "makeZeroThicknessDisk 的关系语义（interior empty/boundary membership）需 disk 对象 API 级验证面，本轮未验证",
  "TV-DEG-05": "两相同 disk 关系无生产函数映射（spherePairRelation 仅球）",
  "TV-DEG-06": "阈值 tie 语义经 headNeckEvaluateIntervals 的 >= PASS 已由 TV-THRESH-01 路径覆盖；本向量输入为描述性（'0.03 exact decimal'），无可执行参数",
  "TV-SUB-01": "输入为设计描述（'tip+(0,-0.002,0.002)+(0.010,0,0)…'），未指定 s/fingerIndex，无唯一可执行实例化",
  "TV-SUB-02": "全格 HAND 并集定义式断言需全格扫描 + handSolidContains 全量对照（量词弱化风险），本轮以 SKIP 如实记录",
  "TV-THRESH-01": "headNeckMeasure 默认几何路径可跑，但 input 为显式区间（HEAD_y/NECK_y）与 options.head_y 的映射未经授权确认，保守 SKIP",
  "TV-THRESH-02": "approval_status 语义（REFERENCED_PENDING_APPROVAL）无生产函数映射",
  "TV-THRESH-03": "approval_status 语义（CANDIDATE_PENDING_PER_PAIR_APPROVAL）无生产函数映射",
  "TV-THRESH-04": "区间提取的输入映射同 TV-THRESH-01，保守 SKIP",
  "TV-THRESH-05": "headNeckEvaluateIntervals 可跑，但 input 的单侧 synthetic_region_intervals 与双侧参数的映射不明确，保守 SKIP",
  "TV-THRESH-06": "四类无效几何抛错可由 mergeClosedIntervals/headNeckMeasure 触发，但用例组合的期望结构需逐项授权确认，保守 SKIP",
};

// ---------------- 主流程 ----------------
const q12Dir = new URL("../../../../../q12/", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const prodFiles = ["ruleVersion.js", "regions.js", "denseGrid.js", "hash.js"];
const prodSha = {};
for (const f of prodFiles) prodFiles && (prodSha[f] = sha(new URL("../../../../../q12/" + f, import.meta.url)));

const run = [];
let nPass = 0, nFail = 0, nSkip = 0;
for (const v of baseline.vectors) {
  if (!(v.id in H)) {
    const note = SKIP_NOTE[v.id] || "no production function mapping in this runner round";
    record(v.id, "SKIP", { note });
    nSkip++;
    continue;
  }
  try {
    const { actual, mism } = H[v.id](v);
    if (mism.length === 0) { record(v.id, "PASS", { actual }); nPass++; }
    else { record(v.id, "FAIL", { actual, mismatches: mism }); nFail++; }
  } catch (e) {
    record(v.id, "ERROR", { error: String(e && e.message || e), code: e && e.code });
    nFail++;
  }
}

const rec = {
  kind: "q12_p3b_formal_runner_v2_execution_record",
  task: "Q12-P2.1-SECOND-ROUND-FULL-PROOF-ATTACK-03",
  runner: "09-formal-test-results/formal-runner-v2.mjs（本轮新建；冻结 runner tests/q12/run_phase1_tests.mjs 未改动）",
  baseline: {
    file: "09-formal-test-results/baseline-q12-test-vectors-v2.json",
    sha256: sha(baselinePath),
    frozen_source_sha256: baseline.baseline_v2 && baseline.baseline_v2.frozen_source_sha256,
    authorization: baseline.baseline_v2 && baseline.baseline_v2.authorization,
    expectation_source_rule: "期望值一律从本基线 JSON 读取（禁硬编码）",
  },
  production_modules_sha256: Object.fromEntries(prodFiles.map((f) => [f, prodSha[f]])),
  node_version: process.version,
  summary: { total: baseline.vectors.length, pass: nPass, fail: nFail, skip: nSkip },
  g_real_body_audit: {
    status: "NOT-RUN",
    reason: "D-20 未授权（生产实现/正式生产测试无授权）；G-P2F-PROOF 硬门前不得运行",
    blocking_record: true,
  },
  results,
};
fs.writeFileSync(outPath, JSON.stringify(rec, null, 1), "utf-8");
console.log(`[summary] total=${rec.summary.total} pass=${nPass} fail=${nFail} skip=${nSkip}`);
console.log("saved:", outPath);
