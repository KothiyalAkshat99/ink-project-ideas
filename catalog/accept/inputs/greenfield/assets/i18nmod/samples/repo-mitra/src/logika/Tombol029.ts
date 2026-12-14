// mitra-app Tombol029
import { t, tp } from '@kedai/lang';

export function tombol029(rows: { label: string }[]): string[] {
  const head = t('mitra.summary.hint');
  return [head, ...rows.map((t) => t.label)];
}

