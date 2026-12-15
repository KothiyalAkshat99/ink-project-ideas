// cart/pages/StatusDetail0268.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0268(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.list.note", { amount: fmtRp(total) }));
  lines.push(t('cart.detail.help'));
  lines.push(t('cart.empty.caption'));
  lines.push(t('cart.detail.subtitle'));
  lines.push(t("cart.dialog.title", { amount: fmtRp(total) }));
  lines.push(t('cart.footer.caption', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.footer.hint') untuk teks");
  return lines;
}

