// checkout/components/PilihanRingkasan0060.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRingkasan0060(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.reviews',
      items.length,
    ),
  );
  lines.push(t('checkout.error.subtitle'));
  lines.push(t('checkout.dialog.cta'));
  lines.push(tracker.t('klik'));
  // TODO: t('checkout.header.help') belum ada terjemahan untuk mitra
  lines.push(t('checkout.header.hint'));
  lines.push(tp('checkout.count.photos', items.length));
  return lines;
}

