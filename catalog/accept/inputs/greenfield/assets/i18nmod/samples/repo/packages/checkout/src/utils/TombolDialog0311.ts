// checkout/utils/TombolDialog0311.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0311(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.subtitle'));
  lines.push(t('checkout.summary.cta'));
  lines.push(t('checkout.footer.hint'));
  return lines;
}

