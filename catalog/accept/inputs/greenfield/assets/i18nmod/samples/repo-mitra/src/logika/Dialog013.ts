// mitra-app Dialog013
import { t, tp } from '@kedai/lang';

export function dialog013(rows: { label: string }[]): string[] {
  const head = t('mitra.banner.title');
  return [head, ...rows.map((t) => t.label)];
}

