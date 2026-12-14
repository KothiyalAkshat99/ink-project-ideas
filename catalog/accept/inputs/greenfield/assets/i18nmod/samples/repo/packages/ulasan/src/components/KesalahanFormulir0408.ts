// ulasan/components/KesalahanFormulir0408.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFormulir0408(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.caption"));
  lines.push(t('ulasan.dialog.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.hint'));
  lines.push(t('ulasan.detail.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.title'));
  lines.push(t('ulasan.error.action'));
  return lines;
}

