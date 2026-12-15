// pengiriman/pages/InfoMenu0385.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0385(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.caption'));
  lines.push(t('pengiriman.form.subtitle'));
  lines.push(t('pengiriman.footer.subtitle', { amount: fmtRp(total) }));
  return lines;
}

