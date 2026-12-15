// ulasan/pages/BantuanDetail0358.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0358(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('ulasan.count.reviews', items.length));
  lines.push(t('ulasan.header.help'));
  lines.push(t("ulasan.form.label"));
  lines.push(t('ulasan.dialog.hint'));
  lines.push(t("ulasan.form.caption"));
  return lines;
}

