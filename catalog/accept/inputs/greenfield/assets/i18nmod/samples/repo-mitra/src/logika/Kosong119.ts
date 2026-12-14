// mitra-app Kosong119
import { t, tp } from '@kedai/lang';

export function kosong119(rows: { label: string }[]): string[] {
  const head = t('mitra.error.hint');
  return [head, ...rows.map((t) => t.label)];
}

