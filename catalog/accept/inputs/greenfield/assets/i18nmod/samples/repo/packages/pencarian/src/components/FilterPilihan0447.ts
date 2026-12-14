// pencarian/components/FilterPilihan0447.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0447(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.subtitle'));
  lines.push(t('pencarian.list.note'));
  lines.push(t('pencarian.list.title', { amount: fmtRp(total) }));
  lines.push(t ('pencarian.list.action'));
  return lines;
}

