// cart/pages/PilihanTombol0019.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.help'));
  // TODO: t('cart.header.help') belum ada terjemahan untuk mitra
  lines.push(t('cart.error.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.header.cta'));
  return lines;
}

