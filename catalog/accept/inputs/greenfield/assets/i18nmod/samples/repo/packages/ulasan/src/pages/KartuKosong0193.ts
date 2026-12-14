// ulasan/pages/KartuKosong0193.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.list.note", { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.form.label') untuk teks");
  lines.push(tp('ulasan.count.orders', items.length));
  lines.push(t('ulasan.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.title'));
  lines.push(t("ulasan.detail.note"));
  return lines;
}

