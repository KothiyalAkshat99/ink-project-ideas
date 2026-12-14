// pengiriman/pages/KosongTabel0286.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0286(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.banner.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.hint'));
  lines.push(t('pengiriman.dialog.action'));
  lines.push(t('pengiriman.banner.action'));
  return lines;
}

