// pengiriman/pages/KosongBanner0091.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBanner0091(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.notice', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.dialog.title", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.subtitle', { amount: fmtRp(total) }));
  return lines;
}

