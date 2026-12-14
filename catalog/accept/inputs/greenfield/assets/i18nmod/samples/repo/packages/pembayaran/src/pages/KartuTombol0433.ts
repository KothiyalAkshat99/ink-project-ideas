// pembayaran/pages/KartuTombol0433.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0433(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.title', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.dialog.help') belum ada terjemahan untuk mitra
  return lines;
}

