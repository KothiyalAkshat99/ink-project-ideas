// checkout/pages/PanelDaftar0403.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0403(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('checkout.footer.subtitle'));
  lines.push("pakai t('checkout.footer.action') untuk teks");
  lines.push(t("checkout.header.title", { amount: fmtRp(total) }));
  lines.push(t("checkout.detail.subtitle"));
  lines.push(t('checkout.empty.cta', { amount: fmtRp(total) }));
  lines.push(t ('checkout.footer.caption'));
  return lines;
}

