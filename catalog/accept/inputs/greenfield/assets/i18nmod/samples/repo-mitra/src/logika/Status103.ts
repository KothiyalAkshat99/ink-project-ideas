// mitra-app Status103
import { t, tp } from '@kedai/lang';

export function status103(rows: { label: string }[]): string[] {
  const head = t('mitra.footer.notice');
  return [head, ...rows.map((t) => t.label)];
}

