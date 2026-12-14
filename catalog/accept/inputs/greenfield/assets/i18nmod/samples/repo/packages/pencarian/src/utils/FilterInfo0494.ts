// pencarian/utils/FilterInfo0494.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterInfo0494(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.vouchers', items.length));
  lines.push(t('pencarian.form.action'));
  lines.push(t ('pencarian.list.notice'));
  lines.push(t('pencarian.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.reviews', items.length));
  lines.push(t('pencarian.dialog.title'));
  return lines;
}

