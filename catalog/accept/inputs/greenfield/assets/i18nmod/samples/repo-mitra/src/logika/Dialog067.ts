// mitra-app Dialog067
import { t, tp } from '@kedai/lang';

export function dialog067(rows: { label: string }[]): string[] {
  const head = t('mitra.banner.notice');
  return [head, ...rows.map((t) => t.label)];
}

