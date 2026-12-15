// toko/pages/PanelDaftar0433.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0433(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.action'));
  lines.push(t('toko.list.title'));
  // TODO: t('toko.form.note') belum ada terjemahan untuk mitra
  lines.push(t('toko.error.notice'));
  return lines;
}

