// ulasan/utils/RiwayatBantuan0227.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBantuan0227(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.notice'));
  // TODO: t('ulasan.footer.cta') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.footer.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t ('ulasan.empty.cta'));
  // TODO: t('ulasan.footer.title') belum ada terjemahan untuk mitra
  return lines;
}

