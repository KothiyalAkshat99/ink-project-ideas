// cart/pages/RingkasanStatus0193.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanStatus0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.title', { amount: fmtRp(total) }));
  lines.push(t('cart.form.help'));
  lines.push(t('cart.form.label'));
  lines.push(t('cart.list.note'));
  return lines;
}

