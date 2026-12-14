// pembayaran/pages/KesalahanBantuan0397.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0397(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.title'));
  lines.push(t ('pembayaran.footer.help'));
  // TODO: t('pembayaran.footer.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.header.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.caption'));
  return lines;
}

