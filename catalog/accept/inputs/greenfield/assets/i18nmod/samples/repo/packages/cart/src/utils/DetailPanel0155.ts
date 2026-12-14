// cart/utils/DetailPanel0155.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPanel0155(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.summary.action", { amount: fmtRp(total) }));
  lines.push(t("cart.list.notice", { amount: fmtRp(total) }));
  lines.push(t('cart.footer.title', { amount: fmtRp(total) }));
  // TODO: t('cart.summary.title') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.label'));
  return lines;
}

