// cart/components/DialogKosong0201.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKosong0201(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.caption'));
  lines.push(t('cart.list.notice', { amount: fmtRp(total) }));
  lines.push(t("cart.detail.subtitle"));
  lines.push(t('cart.footer.action'));
  lines.push(t("cart.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('cart.detail.title', { amount: fmtRp(total) }));
  return lines;
}

