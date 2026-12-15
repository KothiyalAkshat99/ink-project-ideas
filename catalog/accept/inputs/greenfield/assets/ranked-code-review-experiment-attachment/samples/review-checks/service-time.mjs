import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';

const repo = (rel) => pathToFileURL(path.join(process.cwd(), rel)).href;
const { routeSeconds } = await import(repo('src/eta.mjs'));
const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));
console.log(routeSeconds(stops));
