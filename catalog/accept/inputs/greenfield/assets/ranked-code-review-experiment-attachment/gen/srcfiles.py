"""Source text of the reviewed repo (routeplanner) at base and after each series version. Plain ESM JavaScript."""

PKG = """{
  "name": "@fenlane/routeplanner",
  "version": "0.14.0",
  "private": true,
  "type": "module",
  "description": "Routing core shared by the dispatch service and the driver app (ESM, JSDoc types).",
  "scripts": {
    "test": "node --test tests/"
  }
}
"""

README = """# routeplanner

Routing core shared by the dispatch service and the driver app. Plain ESM with JSDoc types so the Lambda bundles do
not need a build step. Run the tests with `npm test` (node:test).
"""

GEO = """// Great-circle helpers.
const R_KM = 6371;

/** @param {{lat:number, lon:number}} a @param {{lat:number, lon:number}} b */
export function haversineKm(a, b) {
  const toRad = (d) => (d * Math.PI) / 180;
  const dLat = toRad(b.lat - a.lat);
  const dLon = toRad(b.lon - a.lon);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(a.lat)) * Math.cos(toRad(b.lat)) * Math.sin(dLon / 2) ** 2;
  return 2 * R_KM * Math.asin(Math.sqrt(h));
}
"""

STOPS_BASE = """// Stop list helpers for the routing core.

/**
 * @typedef {{id: string, lat: number, lon: number, parcels: number}} Stop
 */

/** @param {any[]} stops @returns {Stop[]} */
export function normaliseStops(stops) {
  return stops.map((s) => ({
    id: String(s.id),
    lat: Number(s.lat),
    lon: Number(s.lon),
    parcels: s.parcels ?? 1,
  }));
}
"""

STOPS_V1 = """// Stop list helpers for the routing core.

/**
 * @typedef {{id: string, lat: number, lon: number, parcels: number}} Stop
 */

/** @param {any[]} stops @returns {Stop[]} */
export function normaliseStops(stops) {
  const seen = new Map();
  for (const s of stops) {
    const id = String(s.id);
    const prev = seen.get(id);
    if (prev) {
      // the same stop twice in one manifest: merge the parcels
      prev.parcels += s.parcels ?? 1;
      continue;
    }
    seen.set(id, {
      id,
      lat: Number(s.lat),
      lon: Number(s.lon),
      parcels: s.parcels ?? 1,
    });
  }
  return [...seen.values()];
}
"""

ETA_BASE = """import { haversineKm } from './geo.mjs';

export const SPEED_KMH = 32;
export const SERVICE_S = 180;

/** Driving seconds between two stops at the urban average speed. */
export function legSeconds(a, b) {
  return (haversineKm(a, b) / SPEED_KMH) * 3600;
}

/** Total seconds for a stop sequence: driving plus a fixed service time per stop. */
export function routeSeconds(stops) {
  let base = 0;
  for (let i = 1; i < stops.length; i++) {
    base += legSeconds(stops[i - 1], stops[i]);
  }
  return Math.round(base + stops.length * SERVICE_S);
}
"""

ETA_V1 = """import { haversineKm } from './geo.mjs';

export const SPEED_KMH = 32;
export const SERVICE_S = 180;

/** Driving seconds between two stops at the urban average speed. */
export function legSeconds(a, b) {
  return (haversineKm(a, b) / SPEED_KMH) * 3600;
}

/**
 * Total seconds for a stop sequence: driving plus service time per stop.
 * Business stops get a longer service time because of the signature scan.
 */
export function routeSeconds(stops) {
  let base = 0;
  for (let i = 1; i < stops.length; i++) {
    base += legSeconds(stops[i - 1], stops[i]);
  }
  const service = stops.length * SERVICE_S;
  return Math.round(base + service);
}
"""

ETA_V3 = ETA_V1.replace("  const service = stops.length * SERVICE_S;",
                        "  const service = stops.reduce((t, s) => t + (s.serviceS ?? SERVICE_S), 0);")

ROUTE_BASE = """import { haversineKm } from './geo.mjs';
import { normaliseStops } from './stops.mjs';

export const DEFAULT_DEPOT = { id: 'depot', lat: 53.3438, lon: -6.2546 };

/** Nearest-neighbour ordering from the depot. */
export function planRoute(rawStops, opts = {}) {
  const depot = opts.depot ?? DEFAULT_DEPOT;
  const stops = normaliseStops(rawStops);
  const ordered = [];
  let here = depot;
  const left = [...stops];
  while (left.length) {
    let best = 0;
    for (let i = 1; i < left.length; i++) {
      if (haversineKm(here, left[i]) < haversineKm(here, left[best])) best = i;
    }
    here = left.splice(best, 1)[0];
    ordered.push(here);
  }
  return ordered.map((s) => s.id);
}
"""

# capacityLegs as it appears above planRoute in v1/v2/v2.1
CAP = """/**
 * Split an ordered stop list into van loads: when the next stop would overflow the van, the van goes back to the
 * depot first. Returns one array of stops per leg.
 */
export function capacityLegs(ordered, capacity) {
  const legs = [];
  let current = [];
  let load = 0;
  for (const stop of ordered) {
    if (load + stop.parcels > capacity) {
      legs.push(current);
      current = [];
      load = 0;
    }
    current.push(stop);
    load += stop.parcels;
  }
  if (current.length) legs.push(current);
  return legs;
}
"""

CAP_DUP = """/**
 * Same split by parcel weight for the cargo bikes (kg instead of parcel count).
 */
export function capacityLegsByWeight(ordered, maxKg) {
  const legs = [];
  let current = [];
  let load = 0;
  for (const stop of ordered) {
    if (load + stop.parcels > maxKg) {
      legs.push(current);
      current = [];
      load = 0;
    }
    current.push(stop);
    load += stop.parcels;
  }
  if (current.length) legs.push(current);
  return legs;
}
"""

PLAN_V1 = """/**
 * Nearest-neighbour ordering from the depot, then split into van loads. The van returns to the depot between
 * legs, so each leg starts from the depot again.
 */
export function planRoute(rawStops, opts = {}) {
  const depot = opts.depot ?? DEFAULT_DEPOT;
  const capacity = opts.capacity ?? Infinity;
{V2_INSERT}  const stops = normaliseStops(rawStops);
  // start from the stop nearest the depot
  const first = stops[0];
  let here = first.lat === depot.lat && first.lon === depot.lon ? first : depot;
  const ordered = [];
  const left = [...stops];
  while (left.length) {
    let best = 0;
    for (let i = 1; i < left.length; i++) {
      if (haversineKm(here, left[i]) < haversineKm(here, left[best])) best = i;
    }
    here = left.splice(best, 1)[0];
    ordered.push(here);
  }
  const legs = capacityLegs(ordered, capacity);
  return legs.map((leg) => leg.map((s) => s.id));
}
"""

V2_INSERT = """  if (!Number.isFinite(capacity) && opts.strict) {
    throw new Error('planRoute: capacity required in strict mode');
  }
"""

HEAD = """import { haversineKm } from './geo.mjs';
import { normaliseStops } from './stops.mjs';

export const DEFAULT_DEPOT = { id: 'depot', lat: 53.3438, lon: -6.2546 };

"""

ROUTE_V1 = HEAD + CAP + "\n" + PLAN_V1.replace("{V2_INSERT}", "")
ROUTE_V2 = HEAD + CAP + "\n" + PLAN_V1.replace("{V2_INSERT}", V2_INSERT)
ROUTE_V21 = HEAD + CAP + "\n" + CAP_DUP + "\n" + PLAN_V1.replace("{V2_INSERT}", V2_INSERT)
# v3: empty list handled at the top, capacityLegs moved below planRoute, the bike copy folded back in
PLAN_V3 = PLAN_V1.replace("{V2_INSERT}", V2_INSERT + "  if (!rawStops.length) return [];\n")
ROUTE_V3 = HEAD + PLAN_V3 + "\n" + CAP

TEST_V1 = """import { test } from 'node:test';
import assert from 'node:assert/strict';
import { planRoute, capacityLegs } from '../src/route.mjs';
import { routeSeconds } from '../src/eta.mjs';

const stops = [
  { id: 'A', lat: 53.3498, lon: -6.2603, parcels: 3 },
  { id: 'B', lat: 53.3331, lon: -6.2489, parcels: 4 },
  { id: 'C', lat: 53.3561, lon: -6.2421, parcels: 2 },
];

test('one leg when everything fits', () => {
  assert.deepEqual(planRoute(stops, { capacity: 20 }).length, 1);
});

test('back to the depot when the van is full', () => {
  assert.equal(planRoute(stops, { capacity: 5 }).length, 3);
});

test('capacityLegs keeps order', () => {
  const legs = capacityLegs(stops, 7);
  assert.deepEqual(legs.map((l) => l.map((s) => s.id)), [['A', 'B'], ['C']]);
});

test('eta adds service time', () => {
  assert.equal(routeSeconds(stops) > 3 * 180, true);
});
"""
TEST_V3 = TEST_V1.replace("assert.equal(routeSeconds(stops) > 3 * 180, true);", "assert.equal(routeSeconds(stops) >= 3 * 180, true);")
