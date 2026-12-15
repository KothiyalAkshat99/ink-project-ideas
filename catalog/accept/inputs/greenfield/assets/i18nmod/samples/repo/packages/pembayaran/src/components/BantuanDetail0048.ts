// pembayaran/components/BantuanDetail0048.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.notice', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push(t('pembayaran.summary.cta'));
  lines.push(t('pembayaran.summary.cta', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.dialog.label') belum ada terjemahan untuk mitra
  return lines;
}

