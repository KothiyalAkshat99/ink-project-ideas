// mitra-app Dialog065
import { t, tp } from '@kedai/lang';

export function dialog065(rows: { label: string }[]): string[] {
  const head = t('mitra.list.note');
  return [head, ...rows.map((t) => t.label)];
}

