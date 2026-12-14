// pembayaran/pages/PilihanKartu0178.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKartu0178(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pembayaran.summary.hint'));
  lines.push(t('pembayaran.footer.title'));
  lines.push(t("pembayaran.form.action", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.subtitle'));
  lines.push(t('pembayaran.summary.hint'));
  lines.push(t ('pembayaran.error.note'));
  // TODO: t('pembayaran.error.title') belum ada terjemahan untuk mitra
  return lines;
}

