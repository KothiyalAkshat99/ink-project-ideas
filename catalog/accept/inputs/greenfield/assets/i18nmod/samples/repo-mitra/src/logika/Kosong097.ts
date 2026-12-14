// mitra-app Kosong097
import { t, tp } from '@kedai/lang';

export function kosong097(rows: { label: string }[]): string[] {
  const head = t('mitra.empty.cta');
  return [head, ...rows.map((t) => t.label)];
}

