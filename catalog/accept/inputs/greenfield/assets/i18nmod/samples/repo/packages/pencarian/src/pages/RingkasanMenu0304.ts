// pencarian/pages/RingkasanMenu0304.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanMenu0304(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.note'));
  // TODO: t('pencarian.header.note') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.summary.subtitle'));
  lines.push(tracker.t('klik'));
  // TODO: t('pencarian.header.action') belum ada terjemahan untuk mitra
  return lines;
}

