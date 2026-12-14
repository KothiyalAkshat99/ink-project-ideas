// mitra-app Pilihan053
import { t, tp } from '@kedai/lang';

export function pilihan053(rows: { label: string }[]): string[] {
  const head = t('mitra.list.subtitle');
  return [head, ...rows.map((t) => t.label)];
}

