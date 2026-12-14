// cart/utils/KartuKosong0152.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0152(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  lines.push(t('cart.footer.caption'));
  lines.push(t('cart.form.cta', { amount: fmtRp(total) }));
  lines.push(t ('cart.header.title'));
  lines.push(t('cart.summary.help'));
  lines.push(t('cart.dialog.title', { amount: fmtRp(total) }));
  return lines;
}

