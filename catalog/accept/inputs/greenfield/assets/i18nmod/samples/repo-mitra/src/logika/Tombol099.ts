// mitra-app Tombol099
import { t, tp } from '@kedai/lang';

export function tombol099(rows: { label: string }[]): string[] {
  const head = t('mitra.form.label');
  return [head, ...rows.map((t) => t.label)];
}

