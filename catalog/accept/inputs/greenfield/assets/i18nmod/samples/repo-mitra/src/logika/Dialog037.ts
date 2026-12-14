// mitra-app Dialog037
import { t, tp } from '@kedai/lang';

export function dialog037(rows: { label: string }[]): string[] {
  const head = t('mitra.error.title');
  return [head, ...rows.map((t) => t.label)];
}

