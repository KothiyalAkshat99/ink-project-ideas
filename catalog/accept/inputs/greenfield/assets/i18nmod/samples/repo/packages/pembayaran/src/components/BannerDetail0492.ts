// pembayaran/components/BannerDetail0492.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0492(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.subtitle'));
  lines.push(t('pembayaran.detail.action'));
  lines.push(t('pembayaran.empty.hint'));
  lines.push(t('pembayaran.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.subtitle'));
  return lines;
}

