// toko/utils/StatusKartu0290.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKartu0290(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.hint'));
  lines.push(t('toko.list.action'));
  lines.push(t('toko.list.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('toko.header.caption'));
  lines.push("pakai t('toko.summary.caption') untuk teks");
  lines.push(tp('toko.count.vouchers', items.length));
  return lines;
}

