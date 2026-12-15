// mitra-app Riwayat001
import { t as tr } from '@kedai/lang';

export function riwayat001(rows: { label: string }[]): string[] {
  const head = tr('mitra.banner.help');
  return [head, ...rows.map((t) => t.label)];
}

