// cart/components/TabelKesalahan0150.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKesalahan0150(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.reviews', items.length));
  lines.push(t('cart.banner.help'));
  lines.push(tp('cart.count.orders', items.length));
  lines.push(t("cart.detail.notice"));
  return lines;
}

