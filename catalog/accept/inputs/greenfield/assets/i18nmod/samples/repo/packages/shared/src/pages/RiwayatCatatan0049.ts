// shared/pages/RiwayatCatatan0049.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0049(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.notice'));
  lines.push(t('shared.banner.help'));
  lines.push(t('shared.error.caption', { amount: fmtRp(total) }));
  lines.push(tp('shared.count.stores', items.length));
  return lines;
}

