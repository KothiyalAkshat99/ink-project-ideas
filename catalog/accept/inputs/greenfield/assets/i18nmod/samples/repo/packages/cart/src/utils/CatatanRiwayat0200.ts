// cart/utils/CatatanRiwayat0200.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0200(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('cart.detail.subtitle'));
  lines.push(t('cart.banner.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.form.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

