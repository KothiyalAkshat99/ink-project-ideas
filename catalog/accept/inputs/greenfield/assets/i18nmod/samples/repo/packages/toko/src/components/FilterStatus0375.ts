// toko/components/FilterStatus0375.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterStatus0375(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.dialog.note'));
  lines.push(t('toko.summary.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

