// checkout/pages/KosongBantuan0169.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBantuan0169(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.cta'));
  lines.push(t('checkout.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  return lines;
}

