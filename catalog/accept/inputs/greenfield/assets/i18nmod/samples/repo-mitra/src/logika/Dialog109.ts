// mitra-app Dialog109
import { t, tp } from '@kedai/lang';

export function dialog109(rows: { label: string }[]): string[] {
  const head = t('mitra.banner.label');
  return [head, ...rows.map((t) => t.label)];
}

