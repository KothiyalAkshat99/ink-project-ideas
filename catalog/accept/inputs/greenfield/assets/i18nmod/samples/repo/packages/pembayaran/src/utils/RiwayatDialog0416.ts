// pembayaran/utils/RiwayatDialog0416.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0416(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.summary.note"));
  lines.push(t('pembayaran.header.notice'));
  lines.push(t('pembayaran.detail.subtitle'));
  lines.push(tp("pembayaran.count.items", items.length));
  lines.push(t('pembayaran.header.subtitle'));
  lines.push(t("pembayaran.header.subtitle"));
  lines.push(
    tp(
      'pembayaran.count.photos',
      items.length,
    ),
  );
  return lines;
}

