// ulasan/utils/BannerFilter0272.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFilter0272(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.caption'));
  lines.push(t('ulasan.empty.caption'));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  lines.push(t("ulasan.banner.cta"));
  // TODO: t('ulasan.footer.caption') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.header.caption'));
  lines.push(tracker.t('klik'));
  return lines;
}

