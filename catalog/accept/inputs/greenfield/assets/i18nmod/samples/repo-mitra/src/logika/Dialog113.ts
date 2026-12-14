// mitra-app Dialog113
import { t, tp } from '@kedai/lang';

export function dialog113(rows: { label: string }[]): string[] {
  const head = t('mitra.list.caption');
  return [head, ...rows.map((t) => t.label)];
}

