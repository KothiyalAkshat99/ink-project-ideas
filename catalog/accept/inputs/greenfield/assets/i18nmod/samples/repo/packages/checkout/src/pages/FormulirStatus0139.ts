// checkout/pages/FormulirStatus0139.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirStatus0139(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.help', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.header.note', { amount: fmtRp(total) }));
  lines.push(t('checkout.error.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.help', { amount: fmtRp(total) }));
  lines.push(tp('checkout.count.items', items.length));
  return lines;
}

