// mitra-app Tombol005
import { t, tp } from '@kedai/lang';

export function tombol005(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.subtitle');
  return [head, ...rows.map((t) => t.label)];
}

