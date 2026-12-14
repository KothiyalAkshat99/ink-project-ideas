// pembayaran/pages/CatatanBanner0043.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanBanner0043(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.error.notice') untuk teks");
  lines.push(
    tp(
      "pembayaran.count.vouchers",
      items.length,
    ),
  );
  lines.push(t("pembayaran.header.cta", { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t(`errors.payment.${status}`));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.empty.subtitle', { amount: fmtRp(total) }));
  return lines;
}

