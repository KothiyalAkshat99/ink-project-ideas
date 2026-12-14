// cart/utils/InfoPanel0380.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPanel0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.title', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.detail.action'));
  lines.push(t("cart.banner.notice"));
  return lines;
}

