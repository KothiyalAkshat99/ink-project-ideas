// checkout/pages/RiwayatBanner0136.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBanner0136(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  lines.push(t('checkout.detail.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.label'));
  lines.push(t('checkout.empty.notice'));
  // TODO: t('checkout.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.subtitle'));
  return lines;
}

