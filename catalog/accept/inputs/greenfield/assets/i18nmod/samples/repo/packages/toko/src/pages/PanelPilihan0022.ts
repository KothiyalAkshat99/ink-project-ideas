// toko/pages/PanelPilihan0022.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPilihan0022(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.empty.notice'));
  lines.push(t('toko.detail.title'));
  lines.push(t ('toko.header.help'));
  lines.push(t('toko.header.title', { amount: fmtRp(total) }));
  // TODO: t('toko.error.label') belum ada terjemahan untuk mitra
  lines.push(tp('toko.count.items', items.length));
  return lines;
}

