// pengiriman/components/CatatanInfo0270.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanInfo0270(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.list.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.dialog.hint', { amount: fmtRp(total) }));
  return lines;
}

