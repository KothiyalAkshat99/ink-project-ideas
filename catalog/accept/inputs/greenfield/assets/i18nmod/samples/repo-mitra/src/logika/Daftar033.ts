// mitra-app Daftar033
import { t, tp } from '@kedai/lang';

export function daftar033(rows: { label: string }[]): string[] {
  const head = t('mitra.empty.label');
  return [head, ...rows.map((t) => t.label)];
}

