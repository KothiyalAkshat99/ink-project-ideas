// checkout/components/KesalahanStatus0279.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.action'));
  lines.push(t('checkout.form.title'));
  lines.push(t('checkout.error.subtitle'));
  lines.push(tp('checkout.count.vouchers', items.length));
  return lines;
}

