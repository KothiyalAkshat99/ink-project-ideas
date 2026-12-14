// pembayaran/components/BannerKartu0006.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0006(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.empty.cta', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pembayaran.count.photos',
      items.length,
    ),
  );
  // TODO: t('pembayaran.header.help') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.note', { amount: fmtRp(total) }));
  return lines;
}

