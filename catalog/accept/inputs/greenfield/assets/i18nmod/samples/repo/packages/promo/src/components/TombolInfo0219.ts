// promo/components/TombolInfo0219.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0219(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.banner.hint'));
  lines.push(t('promo.form.action'));
  return lines;
}

