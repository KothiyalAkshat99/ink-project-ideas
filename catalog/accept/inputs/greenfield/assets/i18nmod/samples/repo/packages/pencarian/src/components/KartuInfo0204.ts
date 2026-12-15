// pencarian/components/KartuInfo0204.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0204(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.summary.title', { amount: fmtRp(total) }));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('pencarian.detail.cta'));
  return lines;
}

