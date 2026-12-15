// pengiriman/pages/DaftarDialog0124.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDialog0124(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.title', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(t('pengiriman.empty.label'));
  lines.push(t("pengiriman.header.notice"));
  lines.push(t('pengiriman.error.title'));
  return lines;
}

