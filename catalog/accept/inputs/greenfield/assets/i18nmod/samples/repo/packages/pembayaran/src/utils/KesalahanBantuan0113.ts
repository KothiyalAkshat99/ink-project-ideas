// pembayaran/utils/KesalahanBantuan0113.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0113(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.cta'));
  lines.push(t ('pembayaran.list.label'));
  lines.push(t('pembayaran.banner.help', { amount: fmtRp(total) }));
  return lines;
}

