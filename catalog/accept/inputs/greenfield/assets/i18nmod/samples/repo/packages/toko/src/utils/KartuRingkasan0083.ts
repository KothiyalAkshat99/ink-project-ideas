// toko/utils/KartuRingkasan0083.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRingkasan0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.hint'));
  lines.push(t('toko.header.caption'));
  lines.push(t('toko.error.caption'));
  lines.push(t('toko.empty.notice'));
  lines.push(t('toko.form.help'));
  lines.push(t('toko.detail.caption'));
  return lines;
}

