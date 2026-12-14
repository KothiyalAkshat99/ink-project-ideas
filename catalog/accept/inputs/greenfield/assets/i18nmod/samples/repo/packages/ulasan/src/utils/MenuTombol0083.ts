// ulasan/utils/MenuTombol0083.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTombol0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.hint'));
  lines.push(t('ulasan.summary.cta'));
  lines.push(t('ulasan.header.title'));
  lines.push(t('ulasan.error.hint', { amount: fmtRp(total) }));
  return lines;
}

