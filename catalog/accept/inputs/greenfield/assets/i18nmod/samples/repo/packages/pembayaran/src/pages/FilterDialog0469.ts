// pembayaran/pages/FilterDialog0469.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDialog0469(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.title'));
  lines.push(t('pembayaran.footer.hint'));
  lines.push(t('pembayaran.list.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.subtitle'));
  return lines;
}

