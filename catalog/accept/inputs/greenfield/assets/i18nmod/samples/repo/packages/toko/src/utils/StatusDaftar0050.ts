// toko/utils/StatusDaftar0050.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDaftar0050(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tp('toko.count.photos', items.length));
  lines.push(t("toko.detail.label", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push("pakai t('toko.detail.subtitle') untuk teks");
  return lines;
}

