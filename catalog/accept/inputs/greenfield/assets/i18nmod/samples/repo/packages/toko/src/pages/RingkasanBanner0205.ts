// toko/pages/RingkasanBanner0205.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBanner0205(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.cta'));
  lines.push(tp("toko.count.items", items.length));
  lines.push(
    tp(
      'toko.count.items',
      items.length,
    ),
  );
  // TODO: t('toko.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('toko.error.action'));
  return lines;
}

