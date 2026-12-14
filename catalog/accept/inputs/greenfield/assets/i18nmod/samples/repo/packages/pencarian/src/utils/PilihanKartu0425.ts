// pencarian/utils/PilihanKartu0425.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0425(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.reviews', items.length));
  lines.push(t("pencarian.empty.note"));
  lines.push(t('pencarian.form.note', { amount: fmtRp(total) }));
  lines.push(t('order.status.' + status));
  return lines;
}

