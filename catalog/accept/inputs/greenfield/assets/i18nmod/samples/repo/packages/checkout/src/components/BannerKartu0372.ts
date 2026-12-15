// checkout/components/BannerKartu0372.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0372(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.note'));
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  lines.push(t ('checkout.empty.help'));
  lines.push(t("checkout.empty.subtitle", { amount: fmtRp(total) }));
  lines.push(t('checkout.header.action'));
  lines.push(t('checkout.dialog.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

