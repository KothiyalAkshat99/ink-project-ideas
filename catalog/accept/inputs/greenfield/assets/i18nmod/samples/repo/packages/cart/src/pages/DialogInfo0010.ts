// cart/pages/DialogInfo0010.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogInfo0010(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "cart.count.photos",
      items.length,
    ),
  );
  lines.push(t('cart.header.cta', { amount: fmtRp(total) }));
  lines.push(t ('cart.footer.hint'));
  lines.push(t('cart.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

