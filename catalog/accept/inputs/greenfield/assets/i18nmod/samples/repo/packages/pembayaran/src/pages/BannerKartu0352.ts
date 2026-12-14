// pembayaran/pages/BannerKartu0352.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0352(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.stores', items.length));
  return lines;
}

