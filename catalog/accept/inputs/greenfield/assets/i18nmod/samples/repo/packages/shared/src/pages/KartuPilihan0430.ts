// shared/pages/KartuPilihan0430.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPilihan0430(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.notice', { amount: fmtRp(total) }));
  lines.push(t('shared.list.title'));
  lines.push(t('shared.banner.notice', { amount: fmtRp(total) }));
  return lines;
}

