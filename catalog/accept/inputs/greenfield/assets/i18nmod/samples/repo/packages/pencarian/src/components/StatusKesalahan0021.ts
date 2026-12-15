// pencarian/components/StatusKesalahan0021.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0021(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.note', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.orders', items.length));
  lines.push(t('pencarian.detail.title', { amount: fmtRp(total) }));
  lines.push(t("pencarian.detail.title"));
  return lines;
}

