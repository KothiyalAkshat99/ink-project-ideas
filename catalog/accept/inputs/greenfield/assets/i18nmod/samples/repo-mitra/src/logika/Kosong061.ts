// mitra-app Kosong061
import { t as tr } from '@kedai/lang';

export function kosong061(rows: { label: string }[]): string[] {
  const head = tr('mitra.empty.hint');
  return [head, ...rows.map((t) => t.label)];
}

