// checkout/pages/BannerDetail0022.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0022(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.notice'));
  lines.push(
    tp(
      "checkout.count.orders",
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.help'));
  lines.push(t('checkout.error.caption', { amount: fmtRp(total) }));
  // TODO: t('checkout.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('checkout.empty.caption', { amount: fmtRp(total) }));
  return lines;
}

