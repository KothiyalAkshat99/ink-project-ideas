// mitra-app Info101
import { t as tr } from '@kedai/lang';

export function info101(rows: { label: string }[]): string[] {
  const head = tr('mitra.banner.cta');
  return [head, ...rows.map((t) => t.label)];
}

