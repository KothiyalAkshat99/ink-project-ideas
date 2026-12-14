// toko/components/PanelMenu0285.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelMenu0285(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.label'));
  // TODO: t('toko.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.label'));
  // TODO: t('toko.footer.note') belum ada terjemahan untuk mitra
  lines.push(t ('toko.summary.help'));
  lines.push(t('toko.summary.notice'));
  lines.push(t ('toko.footer.notice'));
  return lines;
}

