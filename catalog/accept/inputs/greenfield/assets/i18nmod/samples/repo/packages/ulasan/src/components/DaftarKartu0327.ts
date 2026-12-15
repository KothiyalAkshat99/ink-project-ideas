// ulasan/components/DaftarKartu0327.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0327(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.title'));
  lines.push(t("ulasan.detail.cta"));
  lines.push(t('ulasan.error.label'));
  lines.push(t('ulasan.error.subtitle'));
  lines.push(t('ulasan.dialog.label'));
  lines.push(tp('ulasan.count.reviews', items.length));
  return lines;
}

