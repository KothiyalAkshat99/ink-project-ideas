// mitra-app Panel007
import { t, tp } from '@kedai/lang';

export function panel007(rows: { label: string }[]): string[] {
  const head = t('mitra.header.label');
  return [head, ...rows.map((t) => t.label)];
}

