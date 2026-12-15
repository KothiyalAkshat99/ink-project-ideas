// mitra-app Detail077
import { t, tp } from '@kedai/lang';

export function detail077(rows: { label: string }[]): string[] {
  const head = t('mitra.form.action');
  return [head, ...rows.map((t) => t.label)];
}

