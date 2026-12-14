// mitra-app Bantuan085
import { t, tp } from '@kedai/lang';

export function bantuan085(rows: { label: string }[]): string[] {
  const head = t('mitra.dialog.title');
  return [head, ...rows.map((t) => t.label)];
}

