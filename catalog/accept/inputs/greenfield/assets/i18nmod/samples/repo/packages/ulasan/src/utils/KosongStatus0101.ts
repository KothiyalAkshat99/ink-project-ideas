// ulasan/utils/KosongStatus0101.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongStatus0101(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.header.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.banner.notice'));
  lines.push(t('ulasan.banner.caption'));
  // TODO: t('ulasan.error.caption') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.detail.notice'));
  return lines;
}

