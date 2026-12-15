// mitra-app Banner031
import { t as tr } from '@kedai/lang';

export function banner031(rows: { label: string }[]): string[] {
  const head = tr('mitra.summary.action');
  return [head, ...rows.map((t) => t.label)];
}

