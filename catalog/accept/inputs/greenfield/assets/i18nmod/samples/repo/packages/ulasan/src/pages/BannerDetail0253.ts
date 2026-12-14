// ulasan/pages/BannerDetail0253.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0253(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.header.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.detail.title'));
  return lines;
}

