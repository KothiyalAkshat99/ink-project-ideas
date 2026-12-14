// mitra-app Status079
import { t, tp } from '@kedai/lang';

export function status079(rows: { label: string }[]): string[] {
  const head = t('mitra.detail.hint');
  return [head, ...rows.map((t) => t.label)];
}

