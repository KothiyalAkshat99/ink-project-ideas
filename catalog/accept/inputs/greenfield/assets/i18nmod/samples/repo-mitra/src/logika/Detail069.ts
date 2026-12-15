// mitra-app Detail069
import { t, tp } from '@kedai/lang';

export function detail069(rows: { label: string }[]): string[] {
  const head = t('mitra.list.notice');
  return [head, ...rows.map((t) => t.label)];
}

