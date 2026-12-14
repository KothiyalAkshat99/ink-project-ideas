// pengiriman/components/FormulirPilihan0471.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0471(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('errors.payment.' + status));
  lines.push(t('pengiriman.form.cta'));
  lines.push(t('pengiriman.footer.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.title'));
  lines.push(t("pengiriman.form.label"));
  lines.push(t('pengiriman.detail.note'));
  lines.push(tp('pengiriman.count.reviews', items.length));
  return lines;
}

