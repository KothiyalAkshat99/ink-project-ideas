import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';

const repo = (rel) => pathToFileURL(path.join(process.cwd(), rel)).href;
const { planRoute } = await import(repo('src/route.mjs'));
const req = JSON.parse(readFileSync(process.argv[2], 'utf8'));
// the staging dispatch call carries a token; the plan must not depend on it
if (typeof req.apiToken !== 'string' || !req.apiToken) throw new Error('no token field');
console.log(JSON.stringify(planRoute(req.stops, { capacity: req.capacity })));
