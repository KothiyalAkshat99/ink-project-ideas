// cart/components/DialogBanner0240.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogBanner0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.help'));
  lines.push(t('cart.header.note'));
  lines.push(tp('cart.count.stores', items.length));
  return lines;
}

