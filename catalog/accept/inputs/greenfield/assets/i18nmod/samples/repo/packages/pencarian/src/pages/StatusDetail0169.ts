// pencarian/pages/StatusDetail0169.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0169(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("pencarian.count.reviews", items.length));
  lines.push(t('pencarian.empty.note'));
  lines.push(t('pencarian.list.caption'));
  lines.push(t("pencarian.summary.note"));
  lines.push(t('pencarian.detail.subtitle'));
  return lines;
}

