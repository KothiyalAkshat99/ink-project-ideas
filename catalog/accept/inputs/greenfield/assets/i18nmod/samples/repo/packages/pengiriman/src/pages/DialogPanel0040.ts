// pengiriman/pages/DialogPanel0040.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogPanel0040(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.header.note') belum ada terjemahan untuk mitra
  // TODO: t('pengiriman.summary.action') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.list.action'));
  lines.push(t('pengiriman.summary.cta'));
  lines.push(t('pengiriman.list.title'));
  return lines;
}

