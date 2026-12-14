// ulasan/components/DetailPanel0396.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPanel0396(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.summary.hint') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.dialog.action'));
  return lines;
}

