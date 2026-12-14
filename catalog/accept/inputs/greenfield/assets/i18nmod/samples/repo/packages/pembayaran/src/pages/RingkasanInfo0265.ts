// pembayaran/pages/RingkasanInfo0265.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanInfo0265(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.note'));
  lines.push(t('pembayaran.summary.help'));
  lines.push(t("pembayaran.header.label", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pembayaran.error.label', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.summary.subtitle', { amount: fmtRp(total) }));
  return lines;
}

