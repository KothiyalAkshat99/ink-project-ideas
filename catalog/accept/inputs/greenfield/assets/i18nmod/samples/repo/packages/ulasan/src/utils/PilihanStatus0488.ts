// ulasan/utils/PilihanStatus0488.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanStatus0488(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.title', { amount: fmtRp(total) }));
  lines.push(t ('ulasan.list.caption'));
  lines.push(t ("ulasan.banner.cta"));
  return lines;
}

