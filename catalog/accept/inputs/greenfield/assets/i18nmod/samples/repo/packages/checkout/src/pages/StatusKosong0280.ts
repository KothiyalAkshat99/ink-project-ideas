// checkout/pages/StatusKosong0280.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0280(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.dialog.action') untuk teks");
  lines.push("pakai t('checkout.empty.subtitle') untuk teks");
  lines.push(
    tp(
      "checkout.count.vouchers",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

