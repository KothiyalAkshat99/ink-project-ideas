// shared/pages/KesalahanRingkasan0340.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRingkasan0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.hint'));
  lines.push(t('shared.header.note', { amount: fmtRp(total) }));
  lines.push(tp('shared.count.stores', items.length));
  lines.push(t('shared.list.notice'));
  lines.push(t('shared.list.caption'));
  lines.push(t('shared.list.notice'));
  return lines;
}

