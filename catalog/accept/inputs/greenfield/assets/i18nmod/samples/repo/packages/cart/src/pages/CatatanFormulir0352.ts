// cart/pages/CatatanFormulir0352.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0352(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.caption'));
  lines.push(t('cart.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.header.help'));
  return lines;
}

