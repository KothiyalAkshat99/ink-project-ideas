// pengiriman/pages/FormulirTombol0247.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTombol0247(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.summary.label'));
  lines.push(t('pengiriman.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.action'));
  lines.push(t ('pengiriman.header.title'));
  lines.push(t ('pengiriman.list.cta'));
  return lines;
}

