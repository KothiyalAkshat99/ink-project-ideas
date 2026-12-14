// pembayaran/utils/RiwayatCatatan0074.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0074(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.title'));
  lines.push(tp('pembayaran.count.photos', items.length));
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t('pembayaran.header.label', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.footer.caption') belum ada terjemahan untuk mitra
  lines.push("pakai t('pembayaran.banner.hint') untuk teks");
  return lines;
}

