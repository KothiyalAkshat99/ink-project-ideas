// pembayaran/utils/TabelRiwayat0062.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRiwayat0062(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.list.caption') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.summary.note') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.header.action', { amount: fmtRp(total) }));
  return lines;
}

