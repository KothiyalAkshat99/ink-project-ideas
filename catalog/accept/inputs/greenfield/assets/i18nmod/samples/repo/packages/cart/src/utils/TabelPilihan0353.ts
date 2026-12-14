// cart/utils/TabelPilihan0353.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPilihan0353(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.note', { amount: fmtRp(total) }));
  lines.push(t('cart.list.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.notice'));
  lines.push(t("cart.summary.cta"));
  return lines;
}

