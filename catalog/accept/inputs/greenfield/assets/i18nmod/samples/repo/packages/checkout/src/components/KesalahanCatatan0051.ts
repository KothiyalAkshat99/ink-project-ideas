// checkout/components/KesalahanCatatan0051.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanCatatan0051(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'checkout.count.reviews',
      items.length,
    ),
  );
  lines.push(tp('checkout.count.vouchers', items.length));
  lines.push(t('checkout.list.note'));
  return lines;
}

