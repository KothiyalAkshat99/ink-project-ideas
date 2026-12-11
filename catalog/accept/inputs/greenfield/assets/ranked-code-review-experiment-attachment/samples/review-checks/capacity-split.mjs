import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';

const repo = (rel) => pathToFileURL(path.join(process.cwd(), rel)).href;
const { capacityLegs } = await import(repo('src/route.mjs'));
const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify(capacityLegs(stops, 7).map((leg) => leg.map((s) => s.id))));
