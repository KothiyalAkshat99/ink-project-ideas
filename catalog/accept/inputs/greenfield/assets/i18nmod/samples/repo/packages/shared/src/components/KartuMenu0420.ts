// shared/components/KartuMenu0420.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuMenu0420(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.list.help'));
  lines.push(t ('shared.header.note'));
  // TODO: t('shared.summary.action') belum ada terjemahan untuk mitra
  return lines;
}

