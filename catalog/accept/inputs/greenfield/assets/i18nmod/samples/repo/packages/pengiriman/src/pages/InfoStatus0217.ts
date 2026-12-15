// pengiriman/pages/InfoStatus0217.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoStatus0217(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.hint'));
  lines.push(tracker.t('klik'));
  // TODO: t('pengiriman.dialog.note') belum ada terjemahan untuk mitra
  return lines;
}

