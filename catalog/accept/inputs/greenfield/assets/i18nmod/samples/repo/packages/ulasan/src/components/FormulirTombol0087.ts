// ulasan/components/FormulirTombol0087.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTombol0087(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.action'));
  lines.push(t ('ulasan.summary.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.detail.help'));
  lines.push(t('ulasan.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.cta'));
  return lines;
}

