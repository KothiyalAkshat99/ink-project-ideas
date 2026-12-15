// toko/components/PanelPilihan0126.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPilihan0126(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.label', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.form.help'));
  lines.push(t('toko.dialog.help'));
  lines.push(t('toko.summary.label'));
  lines.push(t('toko.header.hint', { amount: fmtRp(total) }));
  lines.push(t ('toko.banner.note'));
  return lines;
}

