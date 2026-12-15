// mitra-app Formulir045
import { t, tp } from '@kedai/lang';

export function formulir045(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.action');
  return [head, ...rows.map((t) => t.label)];
}

