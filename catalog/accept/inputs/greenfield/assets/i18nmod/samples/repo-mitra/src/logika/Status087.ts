// mitra-app Status087
import { t, tp } from '@kedai/lang';

export function status087(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.cta');
  return [head, ...rows.map((t) => t.label)];
}

