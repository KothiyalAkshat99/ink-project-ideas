// pengiriman/utils/FilterFormulir0251.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0251(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.list.notice') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.label'));
  lines.push(t('pengiriman.error.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.note'));
  lines.push(t('pengiriman.detail.action'));
  return lines;
}

