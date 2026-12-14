// mitra-app Bantuan081
import { t as tr } from '@kedai/lang';

export function bantuan081(rows: { label: string }[]): string[] {
  const head = tr('mitra.error.hint');
  return [head, ...rows.map((t) => t.label)];
}

