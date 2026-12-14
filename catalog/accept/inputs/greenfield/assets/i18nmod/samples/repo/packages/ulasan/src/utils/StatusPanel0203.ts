// ulasan/utils/StatusPanel0203.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0203(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.summary.notice'));
  lines.push(t('ulasan.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.banner.notice', { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.error.title') untuk teks");
  lines.push(t('ulasan.empty.help'));
  return lines;
}

