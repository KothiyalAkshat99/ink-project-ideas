// pembayaran/utils/RiwayatInfo0227.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatInfo0227(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.help'));
  lines.push(t('pembayaran.error.action', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.list.notice') untuk teks");
  lines.push(t ('pembayaran.dialog.label'));
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

