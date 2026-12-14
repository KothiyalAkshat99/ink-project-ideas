// mitra-app Dialog073
import { t, tp } from '@kedai/lang';

export function dialog073(rows: { label: string }[]): string[] {
  const head = t('mitra.empty.help');
  return [head, ...rows.map((t) => t.label)];
}

