// ulasan/pages/DetailFormulir0439.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailFormulir0439(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.subtitle"));
  lines.push(t('ulasan.empty.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.hint'));
  return lines;
}

