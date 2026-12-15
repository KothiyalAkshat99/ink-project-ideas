// toko/components/DetailMenu0492.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailMenu0492(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.list.help', { amount: fmtRp(total) }));
  return lines;
}

