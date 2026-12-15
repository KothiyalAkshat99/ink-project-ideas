// checkout/pages/PilihanKosong0085.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKosong0085(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.footer.help", { amount: fmtRp(total) }));
  // TODO: t('checkout.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'checkout.count.photos',
      items.length,
    ),
  );
  // TODO: t('checkout.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('checkout.header.help', { amount: fmtRp(total) }));
  lines.push(t("checkout.banner.label"));
  return lines;
}

