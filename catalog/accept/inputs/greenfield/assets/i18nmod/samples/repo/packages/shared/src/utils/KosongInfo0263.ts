// shared/utils/KosongInfo0263.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongInfo0263(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.list.title'));
  lines.push(t('shared.summary.title'));
  lines.push(t('shared.banner.subtitle', { amount: fmtRp(total) }));
  // TODO: t('shared.banner.label') belum ada terjemahan untuk mitra
  return lines;
}

