// pembayaran/pages/TabelMenu0295.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelMenu0295(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.empty.label') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(
    tp(
      "pembayaran.count.reviews",
      items.length,
    ),
  );
  lines.push(t("pembayaran.banner.label"));
  lines.push(t('pembayaran.banner.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

