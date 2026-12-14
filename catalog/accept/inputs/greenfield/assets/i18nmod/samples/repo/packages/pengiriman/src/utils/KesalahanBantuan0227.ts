// pengiriman/utils/KesalahanBantuan0227.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0227(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.cta'));
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(tp('pengiriman.count.orders', items.length));
  lines.push(t('pengiriman.summary.note'));
  lines.push(t("pengiriman.summary.title"));
  lines.push(t('pengiriman.error.note'));
  return lines;
}

