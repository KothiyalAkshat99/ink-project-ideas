// cart/utils/BannerPilihan0299.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPilihan0299(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.empty.action", { amount: fmtRp(total) }));
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(t('cart.empty.note'));
  lines.push(t('cart.form.caption'));
  lines.push(t('cart.footer.note'));
  lines.push(t('cart.summary.title', { amount: fmtRp(total) }));
  return lines;
}

