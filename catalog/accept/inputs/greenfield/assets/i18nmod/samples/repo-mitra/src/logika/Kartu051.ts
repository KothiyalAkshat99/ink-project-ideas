// mitra-app Kartu051
import { t as tr } from '@kedai/lang';

export function kartu051(rows: { label: string }[]): string[] {
  const head = tr('mitra.footer.help');
  return [head, ...rows.map((t) => t.label)];
}

