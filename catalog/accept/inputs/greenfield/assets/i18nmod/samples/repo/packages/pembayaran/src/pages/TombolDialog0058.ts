// pembayaran/pages/TombolDialog0058.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0058(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.action'));
  lines.push(t('pembayaran.error.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.list.title', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.note'));
  // TODO: t('pembayaran.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.summary.subtitle'));
  return lines;
}

