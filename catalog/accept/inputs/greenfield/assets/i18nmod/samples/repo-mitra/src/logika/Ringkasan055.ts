// mitra-app Ringkasan055
import { t, tp } from '@kedai/lang';

export function ringkasan055(rows: { label: string }[]): string[] {
  const head = t('mitra.form.title');
  return [head, ...rows.map((t) => t.label)];
}

