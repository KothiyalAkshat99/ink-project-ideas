// mitra-app Banner049
import { t, tp } from '@kedai/lang';

export function banner049(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.help');
  return [head, ...rows.map((t) => t.label)];
}

