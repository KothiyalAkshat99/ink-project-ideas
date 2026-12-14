// pencarian/utils/StatusPanel0383.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0383(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pencarian.banner.subtitle') untuk teks");
  // TODO: t('pencarian.header.caption') belum ada terjemahan untuk mitra
  // TODO: t('pencarian.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.banner.cta'));
  lines.push(t('pencarian.list.note'));
  return lines;
}

