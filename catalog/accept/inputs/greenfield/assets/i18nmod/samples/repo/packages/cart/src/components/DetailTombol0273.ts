// cart/components/DetailTombol0273.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTombol0273(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.subtitle'));
  lines.push(t('cart.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.cta'));
  lines.push("pakai t('cart.form.label') untuk teks");
  lines.push(t('cart.error.action', { amount: fmtRp(total) }));
  return lines;
}

