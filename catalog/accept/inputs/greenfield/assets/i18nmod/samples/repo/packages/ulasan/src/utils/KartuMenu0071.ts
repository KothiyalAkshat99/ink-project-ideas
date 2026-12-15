// ulasan/utils/KartuMenu0071.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuMenu0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.dialog.caption"));
  lines.push(t("ulasan.summary.subtitle", { amount: fmtRp(total) }));
  return lines;
}

