// pembayaran/pages/InfoBanner0328.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0328(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.subtitle'));
  lines.push(t('pembayaran.dialog.title'));
  lines.push(t('pembayaran.banner.subtitle'));
  lines.push(t('pembayaran.detail.subtitle'));
  return lines;
}

