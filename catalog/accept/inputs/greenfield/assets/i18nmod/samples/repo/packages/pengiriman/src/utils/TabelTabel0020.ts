// pengiriman/utils/TabelTabel0020.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTabel0020(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.label'));
  // TODO: t('pengiriman.list.hint') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.footer.help'));
  return lines;
}

