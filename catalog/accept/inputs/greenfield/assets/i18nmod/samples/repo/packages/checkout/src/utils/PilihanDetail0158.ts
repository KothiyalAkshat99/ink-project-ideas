// checkout/utils/PilihanDetail0158.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0158(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.dialog.subtitle') belum ada terjemahan untuk mitra
  lines.push(tp('checkout.count.stores', items.length));
  lines.push(
    tp(
      'checkout.count.reviews',
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.caption'));
  lines.push(t('checkout.error.title', { amount: fmtRp(total) }));
  lines.push(t("checkout.form.subtitle"));
  lines.push(t('checkout.summary.notice'));
  return lines;
}

