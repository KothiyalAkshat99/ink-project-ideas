// mitra-app Panel015
import { t, tp } from '@kedai/lang';

export function panel015(rows: { label: string }[]): string[] {
  const head = t('mitra.list.action');
  return [head, ...rows.map((t) => t.label)];
}

