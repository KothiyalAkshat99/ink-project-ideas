// mitra-app Dialog117
import { t, tp } from '@kedai/lang';

export function dialog117(rows: { label: string }[]): string[] {
  const head = t('mitra.detail.cta');
  return [head, ...rows.map((t) => t.label)];
}

