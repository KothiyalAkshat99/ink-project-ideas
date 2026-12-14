// shared/utils/PilihanCatatan0275.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0275(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('shared.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t('shared.summary.note'));
  lines.push(t('shared.footer.help'));
  lines.push(t('shared.summary.cta', { amount: fmtRp(total) }));
  return lines;
}

