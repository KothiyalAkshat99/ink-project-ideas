// pembayaran/pages/FilterBanner0418.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0418(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.notice', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.form.help') belum ada terjemahan untuk mitra
  return lines;
}

