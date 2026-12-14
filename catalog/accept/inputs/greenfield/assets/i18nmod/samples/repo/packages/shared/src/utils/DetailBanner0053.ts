// shared/utils/DetailBanner0053.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0053(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.title'));
  lines.push(tracker.t('klik'));
  // TODO: t('shared.header.notice') belum ada terjemahan untuk mitra
  return lines;
}

