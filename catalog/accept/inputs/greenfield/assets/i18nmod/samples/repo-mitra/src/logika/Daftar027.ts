// mitra-app Daftar027
import { t, tp } from '@kedai/lang';

export function daftar027(rows: { label: string }[]): string[] {
  const head = t('mitra.dialog.label');
  return [head, ...rows.map((t) => t.label)];
}

