// pengiriman/utils/KartuTombol0206.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0206(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.summary.title', { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.error.label'));
  // TODO: t('pengiriman.list.notice') belum ada terjemahan untuk mitra
  return lines;
}

