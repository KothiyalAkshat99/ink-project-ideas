// shared/components/FilterMenu0234.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0234(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.cta', { amount: fmtRp(total) }));
  lines.push(t('shared.header.title', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.empty.action'));
  lines.push(t('shared.empty.cta', { amount: fmtRp(total) }));
  // TODO: t('shared.form.help') belum ada terjemahan untuk mitra
  return lines;
}

