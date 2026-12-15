// pembayaran/components/RingkasanKosong0390.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0390(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.note', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.detail.caption') belum ada terjemahan untuk mitra
  return lines;
}

