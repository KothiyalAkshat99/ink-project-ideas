// pengiriman/components/FormulirDaftar0312.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDaftar0312(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.subtitle'));
  lines.push(t('pengiriman.error.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.action'));
  lines.push(t('pengiriman.error.help'));
  lines.push(t('pengiriman.list.subtitle'));
  lines.push(t("pengiriman.list.action", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.notice', { amount: fmtRp(total) }));
  return lines;
}

