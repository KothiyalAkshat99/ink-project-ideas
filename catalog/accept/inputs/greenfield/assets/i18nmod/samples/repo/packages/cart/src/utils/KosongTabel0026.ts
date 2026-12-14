// cart/utils/KosongTabel0026.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0026(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.list.cta'));
  lines.push(t("cart.detail.help"));
  lines.push("pakai t('cart.form.caption') untuk teks");
  lines.push(t('cart.footer.help', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.stores', items.length));
  lines.push(t('cart.footer.title'));
  return lines;
}

