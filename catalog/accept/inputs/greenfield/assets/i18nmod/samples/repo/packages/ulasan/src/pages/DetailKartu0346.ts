// ulasan/pages/DetailKartu0346.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKartu0346(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.error.help') untuk teks");
  lines.push(t("ulasan.list.help", { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.dialog.action'));
  lines.push(t("ulasan.summary.caption"));
  return lines;
}

