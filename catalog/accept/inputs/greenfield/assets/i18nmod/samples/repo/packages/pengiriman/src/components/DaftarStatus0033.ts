// pengiriman/components/DaftarStatus0033.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarStatus0033(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.label', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.detail.note", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.form.label", { amount: fmtRp(total) }));
  return lines;
}

