// pembayaran/pages/KartuPanel0355.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPanel0355(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.note'));
  lines.push(t('pembayaran.summary.label'));
  lines.push(t("pembayaran.form.help", { amount: fmtRp(total) }));
  return lines;
}

