// ulasan/pages/BantuanBanner0109.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0109(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.detail.help'));
  lines.push(t('ulasan.banner.note', { amount: fmtRp(total) }));
  lines.push(t(`order.status.${status}`));
  lines.push(t('ulasan.header.hint', { amount: fmtRp(total) }));
  return lines;
}

