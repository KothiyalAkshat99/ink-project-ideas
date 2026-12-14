// pencarian/pages/DetailTabel0265.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0265(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.empty.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.form.action'));
  return lines;
}

