// pembayaran/components/TombolTabel0111.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTabel0111(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.caption'));
  lines.push(t('pembayaran.banner.hint'));
  return lines;
}

