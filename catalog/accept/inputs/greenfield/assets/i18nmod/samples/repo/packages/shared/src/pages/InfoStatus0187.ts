// shared/pages/InfoStatus0187.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoStatus0187(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t ('shared.header.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.error.help', { amount: fmtRp(total) }));
  return lines;
}

