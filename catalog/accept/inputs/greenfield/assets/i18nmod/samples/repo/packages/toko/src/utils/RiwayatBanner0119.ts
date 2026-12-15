// toko/utils/RiwayatBanner0119.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBanner0119(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("toko.banner.cta"));
  // TODO: t('toko.error.cta') belum ada terjemahan untuk mitra
  lines.push("pakai t('toko.detail.title') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

