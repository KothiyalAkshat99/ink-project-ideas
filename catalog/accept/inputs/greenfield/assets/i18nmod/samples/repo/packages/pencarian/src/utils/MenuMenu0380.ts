// pencarian/utils/MenuMenu0380.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.cta'));
  lines.push(t('pencarian.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.subtitle'));
  lines.push(t('pencarian.list.hint', { amount: fmtRp(total) }));
  return lines;
}

