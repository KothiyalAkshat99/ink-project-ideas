import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';

const repo = (rel) => pathToFileURL(path.join(process.cwd(), rel)).href;
const { planRoute } = await import(repo('src/route.mjs'));
const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));
// an empty manifest must give an empty plan, not a crash
console.log(JSON.stringify(planRoute(stops, { capacity: 10 })));
