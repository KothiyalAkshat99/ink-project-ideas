// mitra-app Bantuan041
import { t as tr } from '@kedai/lang';

export function bantuan041(rows: { label: string }[]): string[] {
  const head = tr('mitra.banner.title');
  return [head, ...rows.map((t) => t.label)];
}

