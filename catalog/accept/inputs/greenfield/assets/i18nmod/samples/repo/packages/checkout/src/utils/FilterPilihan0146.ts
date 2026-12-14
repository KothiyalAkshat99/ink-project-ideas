// checkout/utils/FilterPilihan0146.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0146(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.subtitle'));
  // TODO: t('checkout.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('checkout.header.cta', { amount: fmtRp(total) }));
  return lines;
}

