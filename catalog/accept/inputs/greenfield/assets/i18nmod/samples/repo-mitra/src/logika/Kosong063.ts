// mitra-app Kosong063
import { t, tp } from '@kedai/lang';

export function kosong063(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.action');
  return [head, ...rows.map((t) => t.label)];
}

