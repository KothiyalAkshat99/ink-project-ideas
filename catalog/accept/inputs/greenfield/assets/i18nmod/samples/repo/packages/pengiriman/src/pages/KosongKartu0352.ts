// pengiriman/pages/KosongKartu0352.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKartu0352(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.caption'));
  lines.push(t ("pengiriman.header.cta"));
  lines.push(t('pengiriman.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

