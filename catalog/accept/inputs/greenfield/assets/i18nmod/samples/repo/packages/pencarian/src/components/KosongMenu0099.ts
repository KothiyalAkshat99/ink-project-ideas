// pencarian/components/KosongMenu0099.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongMenu0099(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.notice'));
  lines.push(t('pencarian.dialog.caption', { amount: fmtRp(total) }));
  // TODO: t('pencarian.banner.label') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.empty.help'));
  lines.push(t('pencarian.banner.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.footer.action'));
  return lines;
}

