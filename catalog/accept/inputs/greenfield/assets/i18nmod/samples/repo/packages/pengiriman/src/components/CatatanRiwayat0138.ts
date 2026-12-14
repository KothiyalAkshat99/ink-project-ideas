// pengiriman/components/CatatanRiwayat0138.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0138(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.form.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.dialog.action', { amount: fmtRp(total) }));
  return lines;
}

