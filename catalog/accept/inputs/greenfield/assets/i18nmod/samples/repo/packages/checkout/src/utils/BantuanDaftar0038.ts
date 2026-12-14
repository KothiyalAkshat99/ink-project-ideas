// checkout/utils/BantuanDaftar0038.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDaftar0038(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.caption', { amount: fmtRp(total) }));
  lines.push(t("checkout.footer.hint", { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.caption'));
  lines.push(
    tp(
      "checkout.count.vouchers",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

