// pembayaran/components/KosongDaftar0456.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDaftar0456(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.summary.title'));
  lines.push(tp('pembayaran.count.orders', items.length));
  lines.push(t('pembayaran.empty.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.help'));
  lines.push(t('pembayaran.banner.caption'));
  lines.push("pakai t('pembayaran.detail.note') untuk teks");
  lines.push(
    tp(
      'pembayaran.count.photos',
      items.length,
    ),
  );
  return lines;
}

