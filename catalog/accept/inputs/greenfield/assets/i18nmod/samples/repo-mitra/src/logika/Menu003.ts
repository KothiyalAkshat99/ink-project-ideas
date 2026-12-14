// mitra-app Menu003
import { t, tp } from '@kedai/lang';

export function menu003(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.notice');
  return [head, ...rows.map((t) => t.label)];
}

