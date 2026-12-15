// mitra-app Banner107
import { t, tp } from '@kedai/lang';

export function banner107(rows: { label: string }[]): string[] {
  const head = t('mitra.empty.hint');
  return [head, ...rows.map((t) => t.label)];
}

