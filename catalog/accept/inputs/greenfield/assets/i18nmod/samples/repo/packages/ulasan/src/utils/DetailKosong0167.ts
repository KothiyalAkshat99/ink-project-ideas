// ulasan/utils/DetailKosong0167.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0167(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.caption'));
  lines.push("pakai t('ulasan.dialog.caption') untuk teks");
  lines.push(t("ulasan.error.cta", { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.empty.title') untuk teks");
  lines.push(t("ulasan.list.label"));
  lines.push(t('ulasan.header.caption', { amount: fmtRp(total) }));
  return lines;
}

