// promo/pages/FormulirCatatan0433.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0433(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.summary.subtitle'));
  lines.push(t('promo.header.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.note', { amount: fmtRp(total) }));
  return lines;
}

