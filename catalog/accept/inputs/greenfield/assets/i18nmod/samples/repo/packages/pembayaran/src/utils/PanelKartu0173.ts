// pembayaran/utils/PanelKartu0173.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0173(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.footer.title'));
  lines.push(t('pembayaran.summary.action', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.footer.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.caption'));
  return lines;
}

