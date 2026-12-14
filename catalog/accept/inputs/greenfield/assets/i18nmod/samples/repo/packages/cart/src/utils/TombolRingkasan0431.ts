// cart/utils/TombolRingkasan0431.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRingkasan0431(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.subtitle'));
  lines.push(t('cart.footer.note'));
  lines.push(t('cart.form.help'));
  lines.push(t('cart.footer.note'));
  lines.push(t('cart.error.subtitle'));
  lines.push(tracker.t('klik'));
  return lines;
}

