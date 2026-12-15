// pencarian/pages/MenuDetail0391.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDetail0391(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.header.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.list.cta'));
  lines.push(t('pencarian.detail.caption', { amount: fmtRp(total) }));
  return lines;
}

