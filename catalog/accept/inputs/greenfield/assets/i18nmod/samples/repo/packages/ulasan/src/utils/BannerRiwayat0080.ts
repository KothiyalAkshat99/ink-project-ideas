// ulasan/utils/BannerRiwayat0080.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0080(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.notice'));
  lines.push(t('ulasan.detail.hint'));
  // TODO: t('ulasan.error.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.form.caption'));
  lines.push(t('ulasan.dialog.notice', { amount: fmtRp(total) }));
  return lines;
}

