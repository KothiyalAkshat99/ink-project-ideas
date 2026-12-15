// ulasan/utils/StatusRiwayat0023.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0023(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

