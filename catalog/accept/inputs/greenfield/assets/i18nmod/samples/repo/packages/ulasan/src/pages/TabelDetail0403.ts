// ulasan/pages/TabelDetail0403.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDetail0403(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.title'));
  lines.push(t('ulasan.empty.hint', { amount: fmtRp(total) }));
  lines.push(t ('ulasan.dialog.title'));
  lines.push(t('ulasan.form.hint'));
  return lines;
}

