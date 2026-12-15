// mitra-app Ringkasan019
import { t, tp } from '@kedai/lang';

export function ringkasan019(rows: { label: string }[]): string[] {
  const head = t('mitra.header.help');
  return [head, ...rows.map((t) => t.label)];
}

