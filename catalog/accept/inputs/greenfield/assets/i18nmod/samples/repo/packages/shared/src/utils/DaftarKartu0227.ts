// shared/utils/DaftarKartu0227.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0227(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.title', { amount: fmtRp(total) }));
  lines.push(t('shared.list.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.list.subtitle'));
  return lines;
}

