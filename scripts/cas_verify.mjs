#!/usr/bin/env node
// scripts/cas_verify.mjs: workspace gate for the cas-* skill family (phase 1).
//
// This is THIS workspace's gate (spec §6, plan §4.3), so it may name this
// workspace's paths; the skills themselves may not (spec B-6, SA-3).
// Zero dependencies. Run from anywhere:
//   node scripts/cas_verify.mjs [--binding FILE]
//                                 run every step, exit 0 only if all pass
//   node scripts/cas_verify.mjs --record-pilots [--binding FILE]
//                                 (re)record each pilot app's tree hash in
//                                 scripts/cas_verify.baseline.json (step 7),
//                                 after an intended edit to a pilot
//   node scripts/cas_verify.mjs --tree-hash <dir>...
//                                 print one SHA-256 per directory tree, for BD-12
// Tree hashes exclude node_modules, include empty directories, and hash a
// symlink by its target string (it is never followed).
// Binding (plan §3, SA-6): --binding FILE, else .cas/binding.toml, else the
// bundle's binding.reference.toml.
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, statSync, existsSync, lstatSync, readlinkSync, writeFileSync } from "node:fs";
import { join, resolve, relative, dirname, sep } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SKILLS = join(ROOT, ".claude", "skills");
const CURSOR = join(ROOT, ".cursor", "skills");
const BUNDLE = join(ROOT, "docs", "skills", "cas-skills-bundle", "_cas");
const MIRROR = join(ROOT, "docs", "reference", "agent-sdk");
const BASELINE = join(ROOT, "scripts", "cas_verify.baseline.json");
const CHECK = join(SKILLS, "cas-lifecycle", "scripts", "cas_check.mjs");
const AP = join(SKILLS, "cas-build", "scripts", "cas_ap_check.mjs");
const MANIFESTS = new Set(["package.json", "package-lock.json", "bun.lock", "bun.lockb", "yarn.lock", "pnpm-lock.yaml", "pyproject.toml", "uv.lock", "requirements.txt"]);

// Expected [AP] findings per demo (spec N-8, demo half).
// Pilots (exact: true): "AP-n <file relative to the app>:<line>", and the
//   findings must EQUAL this list, line for line (catches checker noise).
// Others: "AP-n <file relative to the app>", and the findings must CONTAIN
//   these (rule, file) pairs. They are the brainstorm §3 occurrences that still
//   exist (AP-2 was fixed by F1), plus AP-8 (SA-7). email-agent's AP-1 and AP-6
//   are skipped since SA-10: its options end with spreads of caller options
//   that this file can't see.
const EXPECTED = {
  "hello-world": {
    exact: true,
    findings: ["AP-1 hello-world.ts:13", "AP-5 hello-world.ts:15", "AP-6 hello-world.ts:8", "AP-7 hello-world.ts:8", "AP-8 hello-world.ts:8"],
  },
  "simple-chatapp": {
    exact: true,
    findings: ["AP-1 server/ai-client.ts:72", "AP-6 server/ai-client.ts:69", "AP-7 server/ai-client.ts:69", "AP-8 server/ai-client.ts:69"],
  },
  "email-agent": { exact: false, findings: ["AP-4 ccsdk/ai-client.ts", "AP-5 ccsdk/ai-client.ts"] },
  "resume-generator": { exact: false, findings: ["AP-1 resume-generator.ts", "AP-5 resume-generator.ts", "AP-6 resume-generator.ts", "AP-8 resume-generator.ts"] },
  "excel-demo": { exact: false, findings: ["AP-1 src/main/main.ts", "AP-5 src/main/main.ts", "AP-6 src/main/main.ts", "AP-8 src/main/main.ts"] },
  "hello-world-v2": { exact: false, findings: ["AP-3 v2-examples.ts"] },
  "ask-user-question-previews": { exact: false, findings: ["AP-6 server.ts", "AP-8 server.ts"] },
};

// One SHA-256 over a directory tree: every entry's path relative to `dir`
// (with "/" separators) and kind; file bytes; a symlink's target string;
// empty directories count. node_modules is skipped.
function treeHash(dir) {
  const h = createHash("sha256");
  const walk = (d) => {
    for (const e of readdirSync(d).sort()) {
      if (e === "node_modules") continue;
      const p = join(d, e);
      const rel = relative(dir, p).split(sep).join("/");
      const st = lstatSync(p);
      if (st.isSymbolicLink()) h.update(`L ${rel}\0${readlinkSync(p)}\0`);
      else if (st.isDirectory()) {
        h.update(`D ${rel}\0`);
        walk(p);
      } else if (st.isFile()) {
        const b = readFileSync(p);
        h.update(`F ${rel}\0${b.length}\0`);
        h.update(b);
      } else h.update(`O ${rel}\0`);
    }
  };
  if (!lstatSync(dir).isDirectory()) throw new Error(`not a directory: ${dir}`);
  walk(dir);
  return h.digest("hex");
}

// N-6: every package.json and lockfile under each app root (a top-level
// directory with a package.json or pyproject.toml), nested ones included,
// node_modules excluded. Symlinks are not followed.
function manifestHashes() {
  const files = {};
  const walk = (dir) => {
    for (const e of readdirSync(dir).sort()) {
      if (e === "node_modules") continue;
      const p = join(dir, e);
      const st = lstatSync(p);
      if (st.isDirectory()) walk(p);
      else if (st.isFile() && MANIFESTS.has(e)) files[relative(ROOT, p).split(sep).join("/")] = createHash("sha256").update(readFileSync(p)).digest("hex");
    }
  };
  for (const d of readdirSync(ROOT).sort()) {
    if (d.startsWith(".") || d === "node_modules") continue;
    const dir = join(ROOT, d);
    if (!statSync(dir).isDirectory()) continue;
    if (!existsSync(join(dir, "package.json")) && !existsSync(join(dir, "pyproject.toml"))) continue;
    walk(dir);
  }
  return files;
}

function sh(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { cwd: ROOT, encoding: "utf8", ...opts });
  return { code: r.status, out: (r.stdout ?? "") + (r.stderr ?? "") + (r.error ? String(r.error) : "") };
}

function bindingFile(given) {
  if (given) return resolve(given);
  const live = join(ROOT, ".cas", "binding.toml");
  return existsSync(live) ? live : join(BUNDLE, "binding.reference.toml");
}

function bindingValue(file, key) {
  const t = readFileSync(file, "utf8");
  const s = t.match(new RegExp(`^\\s*${key}\\s*=\\s*"([^"]*)"`, "m"));
  if (s) return s[1];
  const l = t.match(new RegExp(`^\\s*${key}\\s*=\\s*\\[([^\\]]*)\\]`, "m"));
  return l ? [...l[1].matchAll(/"([^"]*)"/g)].map((x) => x[1]) : null;
}

// A path relative to the workspace root when it is inside it, else absolute.
function show(p) {
  const r = relative(ROOT, p);
  return r && !r.startsWith("..") ? r : p;
}

function readBaseline() {
  return JSON.parse(readFileSync(BASELINE, "utf8"));
}

function main() {
  const argv = process.argv.slice(2);
  if (argv[0] === "--tree-hash") {
    for (const d of argv.slice(1)) console.log(`${treeHash(resolve(d))}  ${d}`);
    return 0;
  }
  let given = null;
  let record = false;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--binding") given = argv[++i];
    else if (argv[i] === "--record-pilots") record = true;
    else {
      console.log(`cas_verify: unknown argument ${argv[i]}\nusage: node scripts/cas_verify.mjs [--binding FILE] [--record-pilots] | --tree-hash <dir>...`);
      return 2;
    }
  }
  const binding = bindingFile(given);
  if (!existsSync(binding)) {
    console.log(`cas_verify: no binding at ${binding}`);
    return 2;
  }
  const pilotValue = bindingValue(binding, "pilot_apps");
  const pilots = Array.isArray(pilotValue) ? pilotValue : [];

  if (record) {
    if (!pilots.length) {
      console.log(`cas_verify: pilot_apps is empty or missing in ${show(binding)}; nothing to record`);
      return 1;
    }
    const base = readBaseline();
    base.pilotTrees = {};
    for (const app of pilots) base.pilotTrees[app] = treeHash(join(ROOT, app));
    base.pilotTreesTaken = new Date().toISOString();
    base.pilotTreesNote = "BD-12 (SA-9): tree hash of each pilot app (node_modules excluded, empty directories included, symlinks by target). cas_verify.mjs step 7 compares against this; re-record with --record-pilots after an intended edit to a pilot.";
    writeFileSync(BASELINE, JSON.stringify(base, null, 2) + "\n");
    for (const [app, h] of Object.entries(base.pilotTrees)) console.log(`${h}  ${app}`);
    console.log(`cas_verify: recorded ${pilots.length} pilot tree(s) in ${relative(ROOT, BASELINE)}`);
    return 0;
  }

  const results = [];
  const step = (name, pass, detail = "") => {
    results.push(pass);
    console.log(`${pass ? "PASS" : "FAIL"} ${name}${detail ? `\n${detail.replace(/^/gm, "     ")}` : ""}`);
  };

  // 1. Structural check.
  const checkArgs = [CHECK, "--skills-root", SKILLS, "--mirror", MIRROR, "--bundle", BUNDLE, "--binding", binding];
  if (existsSync(CURSOR)) checkArgs.push("--cursor-root", CURSOR);
  const c = sh(process.execPath, checkArgs);
  step("1 CHECK  cas_check.mjs (structure, placeholders, citations, Cursor copies)", c.code === 0, c.code === 0 ? "" : c.out.split("\n").filter((l) => /^FAIL|^cas_check/.test(l)).join("\n"));

  // 2. Checker tests.
  const ap = sh(process.execPath, ["--test", join(SKILLS, "cas-build", "scripts", "cas_ap_check.test.mjs")], { env: { ...process.env, CAS_MIRROR: MIRROR } });
  step("2a APTEST cas_ap_check tests (fixtures, plus no STALE rule against the real mirror)", ap.code === 0, ap.code === 0 ? "" : ap.out.split("\n").filter((l) => /^not ok|^# (pass|fail)/.test(l)).join("\n"));
  const st = sh(process.execPath, ["--test", join(SKILLS, "cas-lifecycle", "scripts", "cas_check.test.mjs")]);
  step("2b STEST  cas_check tests", st.code === 0, st.code === 0 ? "" : st.out.split("\n").filter((l) => /^not ok|^# (pass|fail)/.test(l)).join("\n"));
  const gt = sh(process.execPath, ["--test", join(SKILLS, "cas-guard", "scripts", "cas_guard_check.test.mjs")], { env: { ...process.env, CAS_MIRROR: MIRROR } });
  step("2c GRTEST cas_guard_check tests (fixtures, plus no STALE rule against the real mirror)", gt.code === 0, gt.code === 0 ? "" : gt.out.split("\n").filter((l) => /^not ok|^# (pass|fail)/.test(l)).join("\n"));

  // 3. Expected-findings manifest (N-8 demo half).
  const problems = [];
  for (const [app, exp] of Object.entries(EXPECTED)) {
    const r = sh(process.execPath, [AP, "--mirror", MIRROR, app]);
    if (r.code !== 0 && r.code !== 1) {
      problems.push(`${app}: checker could not verify (exit ${r.code})\n${r.out}`);
      continue;
    }
    const found = r.out
      .split("\n")
      .map((l) => l.match(/^(AP-\d+) (.+?):(\d+) /))
      .filter(Boolean)
      .map((m) => ({ rule: m[1], file: relative(join(ROOT, app), join(ROOT, m[2])).split(sep).join("/"), line: m[3] }));
    const keys = new Set(found.map((f) => (exp.exact ? `${f.rule} ${f.file}:${f.line}` : `${f.rule} ${f.file}`)));
    const missing = exp.findings.filter((f) => !keys.has(f));
    const extra = exp.exact ? [...keys].filter((f) => !exp.findings.includes(f)) : [];
    if (missing.length) problems.push(`${app}: expected but not flagged: ${missing.join("; ")}`);
    if (extra.length) problems.push(`${app}: flagged but not expected (pilot findings are exact, per line): ${extra.join("; ")}`);
  }
  step("3  N-8    expected [AP] findings on the demos (exact per line for pilots, superset per rule and file elsewhere)", problems.length === 0, problems.join("\n"));

  // 4. N-6: demo manifests and lockfiles unchanged since the T-00 baseline.
  const baseline = readBaseline();
  const base = baseline.files;
  const now = manifestHashes();
  const diffs = [];
  for (const f of new Set([...Object.keys(base), ...Object.keys(now)])) {
    if (!(f in now)) diffs.push(`removed: ${f}`);
    else if (!(f in base)) diffs.push(`new: ${f}`);
    else if (base[f] !== now[f]) diffs.push(`changed: ${f}`);
  }
  step("4  N-6    demo package.json and lockfiles (nested ones too) match scripts/cas_verify.baseline.json", diffs.length === 0, diffs.join("\n"));

  // 5. Typecheck each pilot app. No pilots, or no command, is a failure.
  const tc = bindingValue(binding, "typecheck_cmd");
  if (!pilots.length) step("5  tsc    typecheck the pilot apps", false, `pilot_apps is empty or missing in ${show(binding)}`);
  else if (typeof tc !== "string" || !tc || tc.startsWith("<")) step("5  tsc    typecheck the pilot apps", false, `typecheck_cmd is missing in ${show(binding)}`);
  else
    for (const app of pilots) {
      const cmd = tc.replaceAll("{app}", app);
      const r = sh("/bin/sh", ["-c", cmd]);
      step(`5  tsc    ${cmd}`, r.code === 0, r.code === 0 ? "" : r.out.split("\n").slice(0, 15).join("\n"));
    }

  // 6. OKF lint.
  const py = sh("/bin/sh", ["-c", "command -v python || command -v python3"]).out.trim().split("\n")[0] || "python3";
  const lint = sh(py, ["scripts/okf_lint.py"]);
  step("6  LINT   python scripts/okf_lint.py", lint.code === 0, lint.code === 0 ? "" : lint.out.split("\n").slice(-15).join("\n"));

  // 7. BD-12 (SA-9): each pilot's tree matches the recorded hash.
  const trees = baseline.pilotTrees || {};
  if (!pilots.length) step("7  BD-12  pilot trees match the baseline", false, `pilot_apps is empty or missing in ${show(binding)}`);
  for (const app of pilots) {
    let h = null;
    let err = "";
    try {
      h = treeHash(join(ROOT, app));
    } catch (e) {
      err = e.message;
    }
    const want = trees[app];
    const detail = err
      ? `cannot hash ${app}: ${err}`
      : !want
        ? `no recorded tree for ${app}; run node scripts/cas_verify.mjs --record-pilots`
        : h !== want
          ? `${app} changed since ${baseline.pilotTreesTaken ?? "the recording"} (now ${h}, recorded ${want}). If the edit was intended, re-record with --record-pilots`
          : "";
    step(`7  BD-12  ${app} tree matches scripts/cas_verify.baseline.json`, !detail, detail);
  }

  const failed = results.filter((x) => !x).length;
  console.log(`cas_verify: ${results.length - failed}/${results.length} steps pass (binding: ${show(binding)})`);
  return failed ? 1 : 0;
}

try {
  process.exitCode = main();
} catch (e) {
  console.log(`cas_verify: error: ${e && e.stack ? e.stack : e}`);
  process.exitCode = 2;
}
