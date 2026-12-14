// mitra-app Bantuan095
import { t, tp } from '@kedai/lang';

export function bantuan095(rows: { label: string }[]): string[] {
  const head = t('mitra.form.help');
  return [head, ...rows.map((t) => t.label)];
}

