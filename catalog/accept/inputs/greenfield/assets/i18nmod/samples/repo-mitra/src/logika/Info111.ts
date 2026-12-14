// mitra-app Info111
import { t as tr } from '@kedai/lang';

export function info111(rows: { label: string }[]): string[] {
  const head = tr('mitra.summary.cta');
  return [head, ...rows.map((t) => t.label)];
}

