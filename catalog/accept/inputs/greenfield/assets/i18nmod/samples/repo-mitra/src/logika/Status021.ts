// mitra-app Status021
import { t as tr } from '@kedai/lang';

export function status021(rows: { label: string }[]): string[] {
  const head = tr('mitra.error.title');
  return [head, ...rows.map((t) => t.label)];
}

