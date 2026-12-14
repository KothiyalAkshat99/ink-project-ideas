// pengiriman/components/DialogRiwayat0195.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogRiwayat0195(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.caption'));
  lines.push(t('pengiriman.empty.cta'));
  lines.push(t('pengiriman.list.label'));
  lines.push(t('pengiriman.list.note'));
  lines.push(t('pengiriman.empty.notice'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  return lines;
}

