#!/usr/bin/env node
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFileSync } = require('child_process');

function loadSnarkJS() {
  const candidates = [
    'snarkjs',
    path.join(process.cwd(), 'node_modules', 'snarkjs'),
    '/home/hex/.nvm/versions/node/v20.20.2/lib/node_modules/snarkjs',
  ];

  try {
    const globalRoot = execFileSync('npm', ['root', '-g'], { encoding: 'utf8' }).trim();
    candidates.push(path.join(globalRoot, 'snarkjs'));
  } catch (_) {
    // Ignore npm lookup failures; explicit candidates cover this workspace.
  }

  for (const candidate of candidates) {
    try {
      return require(candidate);
    } catch (_) {
      // Try next candidate.
    }
  }

  throw new Error(`Unable to load snarkjs from: ${candidates.join(', ')}`);
}

function nowNs() {
  return process.hrtime.bigint();
}

function elapsedMs(startNs) {
  return Number(nowNs() - startNs) / 1_000_000;
}

function percentile(sorted, p) {
  const idx = Math.min(sorted.length - 1, Math.ceil((p / 100) * sorted.length) - 1);
  return sorted[idx];
}

function summarize(samples) {
  const sorted = [...samples].sort((a, b) => a - b);
  const sum = samples.reduce((acc, value) => acc + value, 0);
  return {
    mean: sum / samples.length,
    median: percentile(sorted, 50),
    p95: percentile(sorted, 95),
    p99: percentile(sorted, 99),
    min: sorted[0],
    max: sorted[sorted.length - 1],
  };
}

function appendCsv(filePath, rows) {
  const headers = [
    'timestamp',
    'scenario',
    'stage',
    'iterations',
    'mean_ms',
    'median_ms',
    'p95_ms',
    'p99_ms',
    'min_ms',
    'max_ms',
    'verification_passed',
    'uppr_decision',
    'emergency_mode',
    'identity_commitment',
    'vrf_token',
    'emergency_audit_tag',
  ];
  const exists = fs.existsSync(filePath);
  const lines = [];
  if (!exists || fs.readFileSync(filePath, 'utf8').trim().length === 0) {
    lines.push(headers.join(','));
  }
  for (const row of rows) {
    lines.push(headers.map((header) => JSON.stringify(String(row[header] ?? ''))).join(','));
  }
  fs.appendFileSync(filePath, `${lines.join('\n')}\n`);
}

function publicSignalMap(publicSignals) {
  return {
    contextHash: publicSignals[0],
    epoch: publicSignals[1],
    emergencyMode: publicSignals[2],
    identityCommitment: publicSignals[3],
    vrfToken: publicSignals[4],
    emergencyAuditTag: publicSignals[5],
  };
}

function simulateUpprVerifier(signals, revokedVrfTokens) {
  if (signals.emergencyMode === '1') {
    return {
      decision: 'GRANT_EMERGENCY',
      alert: `CRITICAL_AUDIT emergencyAuditTag=${signals.emergencyAuditTag}`,
    };
  }

  if (revokedVrfTokens.has(signals.vrfToken)) {
    return {
      decision: 'DENY_REVOKED',
      alert: '',
    };
  }

  return {
    decision: 'GRANT_VALID',
    alert: '',
  };
}

async function timed(fn) {
  const start = nowNs();
  const result = await fn();
  return {
    result,
    ms: elapsedMs(start),
  };
}

async function main() {
  const iterations = Number.parseInt(process.env.BENCH_ITERATIONS || '100', 10);
  const warmups = Number.parseInt(process.env.BENCH_WARMUPS || '5', 10);
  const inputPath = process.env.BENCH_INPUT || 'input.json';
  const scenario = process.env.BENCH_SCENARIO || path.basename(inputPath, '.json');

  const snarkjs = loadSnarkJS();
  const input = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
  const verificationKey = JSON.parse(fs.readFileSync('verification_key.json', 'utf8'));
  const wasmPath = 'credential_js/credential.wasm';
  const zkeyPath = 'credential_final.zkey';

  const proofMs = [];
  const verifyMs = [];
  let lastProof = null;
  let lastSignals = null;
  let verificationPassed = false;

  async function oneIteration(record) {
    const proofTiming = await timed(async () => snarkjs.groth16.fullProve(input, wasmPath, zkeyPath));
    const { proof, publicSignals } = proofTiming.result;
    const verifyTiming = await timed(async () => snarkjs.groth16.verify(verificationKey, publicSignals, proof));

    if (!verifyTiming.result) {
      throw new Error('Generated proof did not verify');
    }

    if (record) {
      proofMs.push(proofTiming.ms);
      verifyMs.push(verifyTiming.ms);
      lastProof = proof;
      lastSignals = publicSignalMap(publicSignals);
      verificationPassed = verifyTiming.result;
    }
  }

  for (let i = 0; i < warmups; i++) {
    await oneIteration(false);
  }

  for (let i = 0; i < iterations; i++) {
    await oneIteration(true);
  }

  const revokedVrfTokens = new Set([
    process.env.MOCK_REVOKED_VRF_TOKEN || '999999999999999999999999999999',
  ]);
  const uppr = simulateUpprVerifier(lastSignals, revokedVrfTokens);

  if (uppr.alert) {
    console.error(uppr.alert);
  }

  const timestamp = new Date().toISOString();
  const proofStats = summarize(proofMs);
  const verifyStats = summarize(verifyMs);
  const rows = [
    ['proof_generation', proofStats],
    ['proof_verification', verifyStats],
  ].map(([stage, stats]) => ({
    timestamp,
    scenario,
    stage,
    iterations,
    mean_ms: stats.mean.toFixed(3),
    median_ms: stats.median.toFixed(3),
    p95_ms: stats.p95.toFixed(3),
    p99_ms: stats.p99.toFixed(3),
    min_ms: stats.min.toFixed(3),
    max_ms: stats.max.toFixed(3),
    verification_passed: String(verificationPassed),
    uppr_decision: uppr.decision,
    emergency_mode: lastSignals.emergencyMode,
    identity_commitment: lastSignals.identityCommitment,
    vrf_token: lastSignals.vrfToken,
    emergency_audit_tag: lastSignals.emergencyAuditTag,
  }));

  appendCsv('benchmarks.csv', rows);
  fs.writeFileSync('benchmark_environment.json', JSON.stringify({
    timestamp,
    scenario,
    input_path: inputPath,
    iterations,
    warmups,
    node: process.version,
    platform: process.platform,
    arch: process.arch,
    cpus: os.cpus().map((cpu) => cpu.model),
    total_memory_mb: Math.round(os.totalmem() / (1024 * 1024)),
    wasm_path: wasmPath,
    zkey_path: zkeyPath,
    verifier: 'UPPR mock verifier using a JavaScript Set as a Bloom filter cascade stand-in.',
    last_public_signals: lastSignals,
    uppr_decision: uppr.decision,
  }, null, 2));

  console.table(rows);
  console.log(`UPPR verifier decision: ${uppr.decision}`);

  if (!lastProof) {
    throw new Error('No proof was generated');
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
