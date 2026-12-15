// pengiriman/components/MenuRingkasan0216.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuRingkasan0216(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.label'));
  return lines;
}

