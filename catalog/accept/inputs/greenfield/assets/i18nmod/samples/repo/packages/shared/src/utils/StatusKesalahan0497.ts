// shared/utils/StatusKesalahan0497.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0497(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.caption'));
  lines.push(t('shared.header.notice', { amount: fmtRp(total) }));
  // TODO: t('shared.list.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

