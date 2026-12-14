// shared/components/TabelRiwayat0225.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRiwayat0225(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.help', { amount: fmtRp(total) }));
  // TODO: t('shared.dialog.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.dialog.hint', { amount: fmtRp(total) }));
  return lines;
}

