// mitra-app Tombol089
import { t, tp } from '@kedai/lang';

export function tombol089(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.subtitle');
  return [head, ...rows.map((t) => t.label)];
}

