// pengiriman/utils/MenuFormulir0107.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFormulir0107(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.title'));
  lines.push(t('pengiriman.form.label', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.list.cta') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.banner.cta'));
  lines.push(t ('pengiriman.banner.caption'));
  lines.push(tp('pengiriman.count.orders', items.length));
  lines.push(t('pengiriman.summary.label', { amount: fmtRp(total) }));
  return lines;
}

