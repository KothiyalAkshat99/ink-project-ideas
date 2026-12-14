// ulasan/pages/DetailCatatan0043.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0043(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.banner.help", { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.detail.subtitle') untuk teks");
  lines.push("pakai t('ulasan.summary.cta') untuk teks");
  lines.push(t('ulasan.dialog.note'));
  return lines;
}

