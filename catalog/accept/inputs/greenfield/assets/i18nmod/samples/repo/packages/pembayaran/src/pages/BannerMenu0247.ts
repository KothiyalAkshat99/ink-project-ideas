// pembayaran/pages/BannerMenu0247.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerMenu0247(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.error.cta"));
  lines.push(t('pembayaran.error.cta'));
  lines.push(t ('pembayaran.banner.label'));
  return lines;
}

