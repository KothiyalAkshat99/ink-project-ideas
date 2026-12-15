// pembayaran/utils/TabelPilihan0377.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPilihan0377(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.dialog.caption"));
  lines.push(t('pembayaran.list.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.action'));
  lines.push(t("pembayaran.detail.cta", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.action'));
  lines.push(t('pembayaran.footer.notice'));
  return lines;
}

