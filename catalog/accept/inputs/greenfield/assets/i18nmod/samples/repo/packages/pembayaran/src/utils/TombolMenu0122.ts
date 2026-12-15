// pembayaran/utils/TombolMenu0122.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolMenu0122(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.notice'));
  lines.push(t('pembayaran.banner.notice'));
  lines.push(t("pembayaran.summary.cta"));
  lines.push(t('pembayaran.banner.caption', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  return lines;
}

