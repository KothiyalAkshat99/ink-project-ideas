// mitra-app Tabel093
import { t, tp } from '@kedai/lang';

export function tabel093(rows: { label: string }[]): string[] {
  const head = t('mitra.detail.help');
  return [head, ...rows.map((t) => t.label)];
}

