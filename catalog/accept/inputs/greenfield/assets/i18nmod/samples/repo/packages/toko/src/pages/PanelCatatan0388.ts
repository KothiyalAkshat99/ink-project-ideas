// toko/pages/PanelCatatan0388.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0388(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("toko.banner.action"));
  lines.push(t('toko.detail.subtitle'));
  lines.push(t("toko.summary.subtitle"));
  lines.push(t('toko.header.action'));
  return lines;
}

