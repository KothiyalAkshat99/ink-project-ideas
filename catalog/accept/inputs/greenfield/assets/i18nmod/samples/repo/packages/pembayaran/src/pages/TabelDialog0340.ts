// pembayaran/pages/TabelDialog0340.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDialog0340(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.action'));
  lines.push(t("pembayaran.empty.note"));
  lines.push(t('pembayaran.dialog.cta', { amount: fmtRp(total) }));
  return lines;
}

