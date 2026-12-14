// cart/pages/RiwayatDaftar0274.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDaftar0274(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.note'));
  lines.push(t('cart.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.subtitle'));
  lines.push(t("cart.dialog.cta"));
  lines.push(t('cart.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.cta', { amount: fmtRp(total) }));
  return lines;
}

