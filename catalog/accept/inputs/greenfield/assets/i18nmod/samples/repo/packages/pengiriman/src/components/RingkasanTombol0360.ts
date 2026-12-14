// pengiriman/components/RingkasanTombol0360.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0360(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.help'));
  lines.push(t('pengiriman.form.hint'));
  lines.push(t('pengiriman.header.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

