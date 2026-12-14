// cart/components/DaftarCatatan0444.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0444(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.label'));
  lines.push(t('cart.detail.notice', { amount: fmtRp(total) }));
  // TODO: t('cart.header.note') belum ada terjemahan untuk mitra
  lines.push(t('cart.banner.action'));
  lines.push(
    tp(
      'cart.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

