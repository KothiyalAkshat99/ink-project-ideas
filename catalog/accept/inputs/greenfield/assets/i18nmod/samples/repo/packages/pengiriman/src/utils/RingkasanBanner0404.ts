// pengiriman/utils/RingkasanBanner0404.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBanner0404(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.action'));
  lines.push(t('pengiriman.form.label'));
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(tp('pengiriman.count.reviews', items.length));
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  return lines;
}

