// pembayaran/pages/FilterBanner0052.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0052(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.notice'));
  lines.push(t ('pembayaran.form.notice'));
  lines.push(t("pembayaran.form.note", { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.banner.note'));
  lines.push(t('pembayaran.error.caption'));
  return lines;
}

