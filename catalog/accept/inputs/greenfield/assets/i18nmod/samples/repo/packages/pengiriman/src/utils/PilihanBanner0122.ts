// pengiriman/utils/PilihanBanner0122.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0122(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.hint'));
  lines.push(t("pengiriman.header.caption"));
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t('pengiriman.error.caption'));
  lines.push(tp('pengiriman.count.orders', items.length));
  return lines;
}

