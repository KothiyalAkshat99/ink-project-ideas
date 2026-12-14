// pencarian/components/FilterBanner0465.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0465(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pencarian.error.cta'));
  lines.push(t('pencarian.list.subtitle'));
  lines.push(t('pencarian.dialog.label'));
  lines.push(t('pencarian.header.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

