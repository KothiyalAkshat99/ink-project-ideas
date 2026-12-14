// mitra-app Tombol071
import { t as tr } from '@kedai/lang';

export function tombol071(rows: { label: string }[]): string[] {
  const head = tr('mitra.dialog.note');
  return [head, ...rows.map((t) => t.label)];
}

