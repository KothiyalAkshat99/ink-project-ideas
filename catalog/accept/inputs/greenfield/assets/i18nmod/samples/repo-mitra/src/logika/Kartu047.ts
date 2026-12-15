// mitra-app Kartu047
import { t, tp } from '@kedai/lang';

export function kartu047(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.label');
  return [head, ...rows.map((t) => t.label)];
}

