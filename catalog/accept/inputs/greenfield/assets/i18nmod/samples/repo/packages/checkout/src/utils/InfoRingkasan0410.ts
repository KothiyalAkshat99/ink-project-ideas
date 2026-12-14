// checkout/utils/InfoRingkasan0410.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRingkasan0410(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('checkout.count.orders', items.length));
  lines.push(t('checkout.list.note'));
  lines.push(t ('checkout.detail.help'));
  // TODO: t('checkout.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t('checkout.header.label'));
  return lines;
}

