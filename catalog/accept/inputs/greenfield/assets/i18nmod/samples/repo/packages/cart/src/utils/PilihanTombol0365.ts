// cart/utils/PilihanTombol0365.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.subtitle'));
  lines.push(t('cart.error.cta'));
  lines.push(t("cart.summary.caption"));
  lines.push(t ('cart.footer.cta'));
  lines.push(t('cart.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.list.help'));
  lines.push("pakai t('cart.list.help') untuk teks");
  return lines;
}

