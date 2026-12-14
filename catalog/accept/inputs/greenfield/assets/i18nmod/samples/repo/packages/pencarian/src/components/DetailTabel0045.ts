// pencarian/components/DetailTabel0045.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0045(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.help'));
  lines.push(t('pencarian.list.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.subtitle'));
  lines.push(t ('pencarian.detail.action'));
  lines.push(t('pencarian.detail.cta'));
  return lines;
}

