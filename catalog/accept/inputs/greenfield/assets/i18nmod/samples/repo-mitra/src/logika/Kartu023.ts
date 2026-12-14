// mitra-app Kartu023
import { t, tp } from '@kedai/lang';

export function kartu023(rows: { label: string }[]): string[] {
  const head = t('mitra.detail.label');
  return [head, ...rows.map((t) => t.label)];
}

