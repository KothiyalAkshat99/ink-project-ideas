// mitra-app Banner057
import { t, tp } from '@kedai/lang';

export function banner057(rows: { label: string }[]): string[] {
  const head = t('mitra.dialog.hint');
  return [head, ...rows.map((t) => t.label)];
}

