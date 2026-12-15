// ulasan/components/FilterRingkasan0123.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRingkasan0123(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("ulasan.banner.hint"));
  // TODO: t('ulasan.banner.caption') belum ada terjemahan untuk mitra
  return lines;
}

