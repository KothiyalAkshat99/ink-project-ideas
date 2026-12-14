// ulasan/components/KesalahanKartu0132.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKartu0132(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.action'));
  lines.push(t('ulasan.header.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.error.note"));
  return lines;
}

