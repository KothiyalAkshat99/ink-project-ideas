// mitra-app Ringkasan017
import { t, tp } from '@kedai/lang';

export function ringkasan017(rows: { label: string }[]): string[] {
  const head = t('mitra.header.note');
  return [head, ...rows.map((t) => t.label)];
}

