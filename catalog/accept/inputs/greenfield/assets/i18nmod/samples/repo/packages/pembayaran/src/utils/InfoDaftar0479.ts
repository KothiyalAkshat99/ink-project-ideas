// pembayaran/utils/InfoDaftar0479.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDaftar0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.cta'));
  lines.push(t('pembayaran.list.notice'));
  lines.push(t('pembayaran.summary.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.hint'));
  lines.push(t('pembayaran.banner.label'));
  lines.push(t('pembayaran.banner.label', { amount: fmtRp(total) }));
  return lines;
}

