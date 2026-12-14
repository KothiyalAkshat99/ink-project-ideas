// mitra-app Status075
import { t, tp } from '@kedai/lang';

export function status075(rows: { label: string }[]): string[] {
  const head = t('mitra.dialog.cta');
  return [head, ...rows.map((t) => t.label)];
}

