// mitra-app Tombol043
import { t, tp } from '@kedai/lang';

export function tombol043(rows: { label: string }[]): string[] {
  const head = t('mitra.empty.subtitle');
  return [head, ...rows.map((t) => t.label)];
}

