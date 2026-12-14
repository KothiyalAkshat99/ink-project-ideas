// toko/pages/PanelCatatan0163.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0163(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("toko.detail.action", { amount: fmtRp(total) }));
  lines.push(t('toko.form.label'));
  lines.push(t('toko.form.title', { amount: fmtRp(total) }));
  return lines;
}

