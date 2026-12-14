// toko/pages/KartuStatus0439.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0439(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.action'));
  lines.push(t('toko.empty.label'));
  return lines;
}

