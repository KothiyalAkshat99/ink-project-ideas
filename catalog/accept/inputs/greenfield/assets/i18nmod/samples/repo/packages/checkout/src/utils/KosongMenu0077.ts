// checkout/utils/KosongMenu0077.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongMenu0077(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.form.help"));
  lines.push(t('checkout.header.cta', { amount: fmtRp(total) }));
  // TODO: t('checkout.banner.notice') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  lines.push(t('checkout.empty.note', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.error.notice'));
  return lines;
}

