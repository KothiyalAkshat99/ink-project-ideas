// mitra-app Catatan025
import { t, tp } from '@kedai/lang';

export function catatan025(rows: { label: string }[]): string[] {
  const head = t('mitra.form.title');
  return [head, ...rows.map((t) => t.label)];
}

