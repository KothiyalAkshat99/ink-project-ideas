// pembayaran/components/RingkasanCatatan0042.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0042(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t('pembayaran.list.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.list.notice', { amount: fmtRp(total) }));
  return lines;
}

