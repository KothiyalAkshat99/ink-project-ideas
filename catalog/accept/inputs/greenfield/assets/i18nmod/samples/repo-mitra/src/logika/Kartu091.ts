// mitra-app Kartu091
import { t as tr } from '@kedai/lang';

export function kartu091(rows: { label: string }[]): string[] {
  const head = tr('mitra.dialog.cta');
  return [head, ...rows.map((t) => t.label)];
}

