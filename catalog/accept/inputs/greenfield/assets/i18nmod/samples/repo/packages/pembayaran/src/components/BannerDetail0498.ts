// pembayaran/components/BannerDetail0498.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0498(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t('pembayaran.detail.hint'));
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t('pembayaran.list.subtitle', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.error.subtitle') belum ada terjemahan untuk mitra
  lines.push(tp('pembayaran.count.items', items.length));
  return lines;
}

