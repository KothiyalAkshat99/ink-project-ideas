// toko/pages/PanelCatatan0169.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0169(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.list.title"));
  lines.push(t('toko.error.caption'));
  // TODO: t('toko.empty.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('toko.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.caption', { amount: fmtRp(total) }));
  return lines;
}

