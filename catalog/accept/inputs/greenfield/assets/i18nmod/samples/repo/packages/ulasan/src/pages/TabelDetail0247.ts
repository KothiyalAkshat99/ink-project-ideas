// ulasan/pages/TabelDetail0247.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDetail0247(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.cta'));
  lines.push(t("ulasan.list.subtitle"));
  lines.push(t('ulasan.list.cta', { amount: fmtRp(total) }));
  return lines;
}

