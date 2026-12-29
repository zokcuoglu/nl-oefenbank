// Network helpers for the live quiz: (1) a second road to the database, (2) one shared clock for all devices.
//
// Why a second road: the Firebase library keeps one long connection open. On some phones (weak wifi, switching to 4G, battery
// saving) that connection hangs for seconds without an error. A plain request (REST) is new every time, so it gets through.
// The same security rules apply to both roads.
//
// Why a shared clock: phone clocks can be wrong by seconds. Every write returns the server's time; from that each
// device works out how far its own clock is off, and "the question opens at 20:15:03.500" means the same moment everywhere.
import { db } from "../js/core.js";

const project = db.app.options.projectId;
const NAME = `projects/${project}/databases/(default)/documents/`;
const BASE = "https://firestore.googleapis.com/v1/";

const ts = iso => { const ms = Date.parse(iso); return { toMillis: () => ms }; };
// REST gives every value with its type ({ integerValue: "5" }); turn it into plain values like the library does
function plain(v) {
  if ("integerValue" in v) return Number(v.integerValue);
  if ("timestampValue" in v) return ts(v.timestampValue);
  if ("nullValue" in v) return null;
  if ("arrayValue" in v) return (v.arrayValue.values || []).map(plain);
  if ("mapValue" in v) return fields(v.mapValue.fields);
  return Object.values(v)[0];
}
const fields = f => Object.fromEntries(Object.entries(f || {}).map(([k, v]) => [k, plain(v)]));
const typed = v => typeof v === "number" ? { integerValue: String(v) } : { stringValue: v };

async function call(user, path, body, ms = 4000) {
  const stop = new AbortController(), t = setTimeout(() => stop.abort(), ms);
  try {
    const r = await fetch(BASE + path, { method: body ? "POST" : "GET", cache: "no-store", signal: stop.signal,
      headers: { Authorization: "Bearer " + await user.getIdToken(), ...(body && { "Content-Type": "application/json" }) }, body: body && JSON.stringify(body) });
    if (!r.ok) throw Object.assign(new Error("REST " + r.status), { status: r.status });
    return await r.json();
  } finally { clearTimeout(t); }
}

// ---------- shared clock ----------
let best = null;             // the sample with the shortest round trip is the most exact one
export const clockKnown = () => !!best;
export const serverNow = () => Date.now() + (best ? best.off : 0);
export function sample(server, t0, t1) { if (!best || t1 - t0 < best.rtt) best = { rtt: t1 - t0, off: server - (t0 + t1) / 2 }; }

// ---------- second road ----------
export const readDoc = async (user, path) => fields((await call(user, NAME + path)).fields);
export const readList = async (user, path) => ((await call(user, NAME + path + "?pageSize=50")).documents || []).map(d => ({ uid: d.name.split("/").pop(), ...fields(d.fields) }));
// All answers to question i of one game
export const readAnswers = async (user, path, i) => (await call(user, NAME + path + ":runQuery", { structuredQuery: { from: [{ collectionId: "cevaplar" }], where: { fieldFilter: { field: { fieldPath: "i" }, op: "EQUAL", value: typed(i) } } } }))
  .filter(x => x.document).map(x => fields(x.document.fields));
// Write a document with at = server time; also sets the shared clock. isNew: fail when it already exists
export async function writeAt(user, path, data, isNew = false) {
  const t0 = Date.now();
  const r = await call(user, NAME.slice(0, -1) + ":commit", { writes: [{ update: { name: NAME + path, fields: Object.fromEntries(Object.entries(data).map(([k, v]) => [k, typed(v)])) },
    updateTransforms: [{ fieldPath: "at", setToServerValue: "REQUEST_TIME" }], ...(isNew && { currentDocument: { exists: false } }) }] });
  sample(Date.parse(r.writeResults[0].transformResults[0].timestampValue), t0, Date.now());
}
