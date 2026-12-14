// cart/components/KartuInfo0207.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0207(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.photos', items.length));
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  lines.push(t('cart.error.help', { amount: fmtRp(total) }));
  lines.push(t('cart.form.hint', { amount: fmtRp(total) }));
  return lines;
}

