// pengiriman/pages/FilterTabel0067.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTabel0067(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.notice'));
  lines.push(t('pengiriman.detail.subtitle'));
  lines.push(t('pengiriman.dialog.label'));
  lines.push(t('pengiriman.dialog.action'));
  lines.push(t('pengiriman.detail.hint'));
  lines.push(t('pengiriman.list.label'));
  return lines;
}

