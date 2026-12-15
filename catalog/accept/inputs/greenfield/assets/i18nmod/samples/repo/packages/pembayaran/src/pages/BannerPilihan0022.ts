// pembayaran/pages/BannerPilihan0022.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPilihan0022(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.hint'));
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t('pembayaran.list.cta'));
  // TODO: t('pembayaran.dialog.label') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.summary.label', { amount: fmtRp(total) }));
  return lines;
}

