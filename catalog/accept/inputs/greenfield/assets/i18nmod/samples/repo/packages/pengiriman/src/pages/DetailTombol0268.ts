// pengiriman/pages/DetailTombol0268.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTombol0268(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.caption'));
  lines.push(t('pengiriman.form.help'));
  lines.push(t('pengiriman.header.subtitle'));
  return lines;
}

