// cart/utils/TabelTombol0098.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTombol0098(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.help', { amount: fmtRp(total) }));
  lines.push(tp('cart.count.vouchers', items.length));
  lines.push(t('cart.empty.label'));
  // TODO: t('cart.dialog.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("cart.detail.title", { amount: fmtRp(total) }));
  return lines;
}

