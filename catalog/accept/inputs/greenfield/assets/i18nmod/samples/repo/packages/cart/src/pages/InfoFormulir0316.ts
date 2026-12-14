// cart/pages/InfoFormulir0316.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFormulir0316(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.notice'));
  lines.push(t('cart.summary.label', { amount: fmtRp(total) }));
  lines.push(t('cart.footer.help'));
  lines.push(t('cart.banner.note', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.help'));
  lines.push(tp('cart.count.photos', items.length));
  return lines;
}

