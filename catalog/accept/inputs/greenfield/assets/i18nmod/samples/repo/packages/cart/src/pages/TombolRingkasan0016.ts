// cart/pages/TombolRingkasan0016.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRingkasan0016(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.cta', { amount: fmtRp(total) }));
  lines.push(t('cart.list.notice'));
  lines.push(t('cart.error.hint'));
  lines.push(t('cart.banner.caption'));
  lines.push(t('cart.footer.help'));
  return lines;
}

