// ulasan/utils/DetailKartu0059.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKartu0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.banner.hint') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.banner.notice'));
  lines.push(t ('ulasan.summary.help'));
  // TODO: t('ulasan.detail.help') belum ada terjemahan untuk mitra
  return lines;
}

