// checkout/utils/KartuKosong0143.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0143(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.subtitle'));
  // TODO: t('checkout.detail.help') belum ada terjemahan untuk mitra
  lines.push(t ('checkout.form.caption'));
  lines.push(
    tp(
      'checkout.count.photos',
      items.length,
    ),
  );
  lines.push(t ('checkout.empty.cta'));
  lines.push(t('checkout.summary.label'));
  // TODO: t('checkout.dialog.hint') belum ada terjemahan untuk mitra
  return lines;
}

