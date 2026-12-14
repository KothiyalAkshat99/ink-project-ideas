// pembayaran/pages/RingkasanInfo0148.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanInfo0148(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.header.subtitle"));
  lines.push(tracker.t('klik'));
  lines.push(tp('pembayaran.count.reviews', items.length));
  return lines;
}

