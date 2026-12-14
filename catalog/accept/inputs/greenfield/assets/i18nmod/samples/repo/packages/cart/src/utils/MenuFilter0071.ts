// cart/utils/MenuFilter0071.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFilter0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.caption', { amount: fmtRp(total) }));
  // TODO: t('cart.list.hint') belum ada terjemahan untuk mitra
  lines.push(t("cart.summary.cta"));
  lines.push(t('cart.form.note'));
  return lines;
}

