// ulasan/components/TombolInfo0102.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0102(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.summary.action'));
  lines.push(t("ulasan.banner.note", { amount: fmtRp(total) }));
  // TODO: t('ulasan.header.title') belum ada terjemahan untuk mitra
  return lines;
}

