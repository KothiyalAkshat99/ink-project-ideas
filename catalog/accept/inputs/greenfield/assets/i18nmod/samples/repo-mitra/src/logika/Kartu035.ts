// mitra-app Kartu035
import { t, tp } from '@kedai/lang';

export function kartu035(rows: { label: string }[]): string[] {
  const head = t('mitra.list.note');
  return [head, ...rows.map((t) => t.label)];
}

