// toko/pages/DetailPilihan0121.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPilihan0121(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("toko.dialog.note"));
  lines.push(t('toko.header.note', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.label'));
  lines.push(t('toko.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.error.action'));
  lines.push(t('toko.error.label'));
  lines.push(t ('toko.header.title'));
  return lines;
}

