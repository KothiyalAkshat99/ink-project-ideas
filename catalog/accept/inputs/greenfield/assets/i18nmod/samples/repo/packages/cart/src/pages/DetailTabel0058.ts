// cart/pages/DetailTabel0058.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0058(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.note'));
  lines.push(t('cart.footer.subtitle'));
  lines.push(t('cart.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('cart.error.cta', { amount: fmtRp(total) }));
  return lines;
}

