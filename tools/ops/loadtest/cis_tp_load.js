// tools/ops/loadtest/cis_tp_load.js — AA-1117 (go-live gate GL-12): the bounded load test of the CIS API and the
// TripPlanner browse path on Dev, with no model call.
//
// Never run this file by hand: tools/ops/loadtest_cis_tp.py runs it after its pre-checks, watches the job tables, the
// alarms and both services while it runs, and stops it on any abort condition (docs/ops/runbooks/load-test-cis-tp.md).
// Reads only. CIS: the Content studio pool and version list of one synthetic tenant (the tenant session the runner
// opens). TripPlanner: the planner web's BFF browse reads (countries, catalog tours, tours by country); never `search`
// (an embedding call).
//
// Scenarios: `cis` and `tp`, each a constant arrival rate for the whole run. Thresholds: the latency objectives of data
// standards C1.3 (p95 per side) and the error rate per side; the error rate aborts the run early (abortOnFail).
import http from "k6/http";
import { Rate } from "k6/metrics";

// Hard ceilings the environment cannot raise (the runner checks the same numbers before it starts). One address meets
// the edge rate rules above them: 1000 requests per 5 minutes on api-cis, 3000 on the planner host.
const HARD_MAX_CIS_RPS = 3;
const HARD_MAX_TP_RPS = 9;
const MIN_MINUTES = 4;
const HARD_MAX_MINUTES = 10;

const CIS = (__ENV.LT_CIS_ORIGIN || "").replace(/\/+$/, "");
const TP = (__ENV.LT_TP_ORIGIN || "").replace(/\/+$/, "");
const TOKEN = open(__ENV.LT_TOKEN_FILE).trim();
const COUNTRIES = JSON.parse(__ENV.LT_TP_COUNTRIES || "[]");
const MINUTES = parseInt(__ENV.LT_DURATION_MIN || "8", 10);
const CIS_RPS = parseInt(__ENV.LT_CIS_RPS || "2", 10);
const TP_RPS = parseInt(__ENV.LT_TP_RPS || "6", 10);
const CIS_P95 = parseInt(__ENV.LT_CIS_P95_MS || "800", 10);
const TP_P95 = parseInt(__ENV.LT_TP_P95_MS || "800", 10);
const MAX_ERRORS = parseFloat(__ENV.LT_MAX_ERROR_RATE || "0.01");

function refuse(why) {
  throw new Error(`cis_tp_load.js refused: ${why}`);
}
const cisZone = /^https:\/\/api-cis\.([a-z0-9.-]+)$/.exec(CIS);
const tpZone = /^https:\/\/tripplanner\.([a-z0-9.-]+)$/.exec(TP);
if (!cisZone || !tpZone || cisZone[1] !== tpZone[1]) refuse("origins must be api-cis.<zone> and tripplanner.<zone>");
if (!(MINUTES >= MIN_MINUTES && MINUTES <= HARD_MAX_MINUTES)) refuse(`duration ${MIN_MINUTES}-${HARD_MAX_MINUTES} min`);
if (!(CIS_RPS >= 1 && CIS_RPS <= HARD_MAX_CIS_RPS)) refuse(`CIS RPS 1-${HARD_MAX_CIS_RPS}`);
if (!(TP_RPS >= 1 && TP_RPS <= HARD_MAX_TP_RPS)) refuse(`TripPlanner RPS 1-${HARD_MAX_TP_RPS}`);
if (!Array.isArray(COUNTRIES) || COUNTRIES.length < 1 || COUNTRIES.length > 20) refuse("1 to 20 countries");
if (!(MAX_ERRORS > 0 && MAX_ERRORS <= 0.05)) refuse("error rate threshold 0-5 %");

// [weight, route group, path builder]; weights add up to 100 per side.
const CIS_MIX = [
  [50, "pool", (i) => `/v1/tours/pool?page=${1 + (i % 5)}&page_size=20`],
  [20, "pool-country", (i) => `/v1/tours/pool?page=1&page_size=20&country=${encodeURIComponent(pick(i))}`],
  [30, "my-versions", () => "/v1/tours/my-versions"],
];
const TP_MIX = [
  [30, "countries", () => "/api/browse?resource=countries"],
  [40, "catalog-tours", () => "/api/browse?resource=catalog-tours"],
  [30, "by-country", (i) => `/api/browse?resource=by-country&country=${encodeURIComponent(pick(i))}`],
];

function pick(i) {
  return COUNTRIES[i % COUNTRIES.length];
}

function choose(mix, i) {
  let r = i % 100;
  for (const [weight, group, path] of mix) {
    if (r < weight) return [group, path(Math.floor(i / 100))];
    r -= weight;
  }
  const last = mix[mix.length - 1];
  return [last[1], last[2](i)];
}

const cisErrors = new Rate("cis_errors"); // any non-2xx, network errors included (a 403 here is an edge block)
const tpErrors = new Rate("tp_errors");

export const options = {
  discardResponseBodies: true,
  insecureSkipTLSVerify: false,
  userAgent: "aa-loadtest-cis-tp/1 (AA-1117)",
  scenarios: {
    cis: {
      executor: "constant-arrival-rate",
      exec: "cis",
      rate: CIS_RPS,
      timeUnit: "1s",
      duration: `${MINUTES}m`,
      preAllocatedVUs: 5,
      maxVUs: 15,
      tags: { side: "cis" },
    },
    tp: {
      executor: "constant-arrival-rate",
      exec: "tp",
      rate: TP_RPS,
      timeUnit: "1s",
      duration: `${MINUTES}m`,
      preAllocatedVUs: 10,
      maxVUs: 30,
      tags: { side: "tp" },
    },
  },
  thresholds: {
    "http_req_duration{side:cis}": [`p(95)<${CIS_P95}`],
    "http_req_duration{side:tp}": [`p(95)<${TP_P95}`],
    cis_errors: [{ threshold: `rate<${MAX_ERRORS}`, abortOnFail: true, delayAbortEval: "1m" }],
    tp_errors: [{ threshold: `rate<${MAX_ERRORS}`, abortOnFail: true, delayAbortEval: "1m" }],
  },
};

let n = 0;

export function cis() {
  const [group, path] = choose(CIS_MIX, n++ * 37 + __VU);
  const res = http.get(`${CIS}${path}`, {
    headers: { Authorization: `Bearer ${TOKEN}` },
    tags: { side: "cis", group },
  });
  cisErrors.add(res.status < 200 || res.status >= 300);
}

export function tp() {
  const [group, path] = choose(TP_MIX, n++ * 37 + __VU);
  const res = http.get(`${TP}${path}`, { tags: { side: "tp", group } });
  tpErrors.add(res.status < 200 || res.status >= 300);
}

export function handleSummary(data) {
  // Metrics only: no token, no response body (bodies are discarded).
  return { [__ENV.LT_SUMMARY_FILE || "loadtest-cis-tp-summary.json"]: JSON.stringify(data.metrics, null, 1) };
}
