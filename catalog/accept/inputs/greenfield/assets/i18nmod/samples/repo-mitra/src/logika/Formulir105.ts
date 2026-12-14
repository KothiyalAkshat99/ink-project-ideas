// mitra-app Formulir105
import { t, tp } from '@kedai/lang';

export function formulir105(rows: { label: string }[]): string[] {
  const head = t('mitra.list.notice');
  return [head, ...rows.map((t) => t.label)];
}

