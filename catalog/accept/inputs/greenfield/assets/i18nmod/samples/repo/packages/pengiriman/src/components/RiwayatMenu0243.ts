// pengiriman/components/RiwayatMenu0243.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatMenu0243(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.form.cta'));
  return lines;
}

