import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';

const repo = (rel) => pathToFileURL(path.join(process.cwd(), rel)).href;
const { byZone } = await import(repo('src/zones.mjs'));
const stops = JSON.parse(readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify(byZone(stops)));
