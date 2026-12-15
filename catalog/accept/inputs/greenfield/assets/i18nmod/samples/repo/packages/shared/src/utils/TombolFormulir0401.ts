// shared/utils/TombolFormulir0401.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolFormulir0401(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.notice'));
  lines.push(t('shipping.courier.' + status));
  lines.push(t('shared.form.cta'));
  lines.push(t('shared.banner.action'));
  lines.push(tp('shared.count.stores', items.length));
  lines.push(t('shared.detail.caption'));
  lines.push(tracker.t('klik'));
  return lines;
}

