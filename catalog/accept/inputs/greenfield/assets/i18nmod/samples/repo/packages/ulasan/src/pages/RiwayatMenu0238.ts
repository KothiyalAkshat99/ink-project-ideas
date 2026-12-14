// ulasan/pages/RiwayatMenu0238.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatMenu0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.form.hint", { amount: fmtRp(total) }));
  lines.push(t("ulasan.empty.action"));
  lines.push(t('ulasan.list.note', { amount: fmtRp(total) }));
  return lines;
}

