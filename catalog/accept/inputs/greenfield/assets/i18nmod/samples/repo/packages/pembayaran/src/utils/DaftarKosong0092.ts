// pembayaran/utils/DaftarKosong0092.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0092(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.cta'));
  lines.push(t("pembayaran.form.subtitle", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.label'));
  lines.push(t('pembayaran.form.subtitle'));
  lines.push(t('pembayaran.error.note'));
  lines.push(t('pembayaran.banner.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.label', { amount: fmtRp(total) }));
  return lines;
}

