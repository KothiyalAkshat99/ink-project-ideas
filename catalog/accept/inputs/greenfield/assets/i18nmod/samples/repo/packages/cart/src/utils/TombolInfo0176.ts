// cart/utils/TombolInfo0176.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0176(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.action', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.subtitle'));
  lines.push(t('cart.empty.label', { amount: fmtRp(total) }));
  lines.push(t("cart.empty.action"));
  lines.push(t('cart.list.label'));
  lines.push(t('cart.form.title', { amount: fmtRp(total) }));
  // TODO: t('cart.header.caption') belum ada terjemahan untuk mitra
  return lines;
}

