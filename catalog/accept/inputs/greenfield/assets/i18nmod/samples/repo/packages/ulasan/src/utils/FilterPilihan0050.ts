// ulasan/utils/FilterPilihan0050.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0050(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.hint'));
  // TODO: t('ulasan.summary.action') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.list.action', { amount: fmtRp(total) }));
  return lines;
}

