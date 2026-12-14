// pembayaran/utils/TabelKartu0383.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKartu0383(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pembayaran.summary.action'));
  lines.push(t('pembayaran.error.help', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.banner.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

