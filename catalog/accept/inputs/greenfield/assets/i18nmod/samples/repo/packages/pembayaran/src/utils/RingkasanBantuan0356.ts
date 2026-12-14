// pembayaran/utils/RingkasanBantuan0356.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBantuan0356(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.note'));
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(t('pembayaran.form.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.footer.notice', { amount: fmtRp(total) }));
  return lines;
}

