// mitra-app Pilihan059
import { t, tp } from '@kedai/lang';

export function pilihan059(rows: { label: string }[]): string[] {
  const head = t('mitra.banner.help');
  return [head, ...rows.map((t) => t.label)];
}

