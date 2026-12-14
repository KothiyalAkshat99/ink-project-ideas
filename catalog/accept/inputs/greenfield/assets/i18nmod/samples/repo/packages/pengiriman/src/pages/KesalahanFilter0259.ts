// pengiriman/pages/KesalahanFilter0259.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFilter0259(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.title'));
  lines.push(t("pengiriman.empty.action"));
  lines.push(t("pengiriman.header.caption", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.help', { amount: fmtRp(total) }));
  return lines;
}

