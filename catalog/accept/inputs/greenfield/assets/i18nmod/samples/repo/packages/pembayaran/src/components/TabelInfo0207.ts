// pembayaran/components/TabelInfo0207.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelInfo0207(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.cta'));
  lines.push(t("pembayaran.form.help", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.list.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.note'));
  lines.push(t('pembayaran.error.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.action'));
  return lines;
}

