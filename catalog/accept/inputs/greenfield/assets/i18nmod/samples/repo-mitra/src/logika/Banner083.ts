// mitra-app Banner083
import { t, tp } from '@kedai/lang';

export function banner083(rows: { label: string }[]): string[] {
  const head = t('mitra.footer.caption');
  return [head, ...rows.map((t) => t.label)];
}

