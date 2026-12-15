// pembayaran/pages/DialogFormulir0466.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0466(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.header.action"));
  lines.push(t('pembayaran.empty.notice'));
  lines.push(t("pembayaran.error.cta", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.list.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.label'));
  lines.push(t('pembayaran.footer.label'));
  return lines;
}

