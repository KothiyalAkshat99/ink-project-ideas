// checkout/components/CatatanDetail0120.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDetail0120(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.dialog.subtitle"));
  lines.push(tp('checkout.count.vouchers', items.length));
  lines.push(
    tp(
      "checkout.count.stores",
      items.length,
    ),
  );
  // TODO: t('checkout.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('checkout.banner.help', { amount: fmtRp(total) }));
  lines.push(t("checkout.summary.cta", { amount: fmtRp(total) }));
  return lines;
}

