// ulasan/pages/BannerKartu0448.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKartu0448(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.form.help'));
  lines.push(tp('ulasan.count.stores', items.length));
  // TODO: t('ulasan.dialog.notice') belum ada terjemahan untuk mitra
  // TODO: t('ulasan.detail.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.dialog.action'));
  return lines;
}

