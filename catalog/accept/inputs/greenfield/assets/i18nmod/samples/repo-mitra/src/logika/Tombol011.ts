// mitra-app Tombol011
import { t as tr } from '@kedai/lang';

export function tombol011(rows: { label: string }[]): string[] {
  const head = tr('mitra.form.action');
  return [head, ...rows.map((t) => t.label)];
}

