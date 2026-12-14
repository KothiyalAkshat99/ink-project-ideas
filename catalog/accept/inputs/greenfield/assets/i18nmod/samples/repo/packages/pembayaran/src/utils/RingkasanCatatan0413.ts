// pembayaran/utils/RingkasanCatatan0413.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0413(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.orders',
      items.length,
    ),
  );
  lines.push("pakai t('pembayaran.header.label') untuk teks");
  lines.push(t('pembayaran.header.help'));
  lines.push(t('pembayaran.form.caption'));
  lines.push(t('pembayaran.list.action'));
  lines.push(t('pembayaran.error.help', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.summary.cta') untuk teks");
  return lines;
}

