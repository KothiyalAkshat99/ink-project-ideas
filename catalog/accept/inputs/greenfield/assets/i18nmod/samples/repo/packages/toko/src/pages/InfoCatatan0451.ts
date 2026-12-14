// toko/pages/InfoCatatan0451.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoCatatan0451(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.summary.notice"));
  lines.push(t ('toko.list.label'));
  lines.push(t('toko.summary.action'));
  lines.push(t('toko.header.title', { amount: fmtRp(total) }));
  lines.push(t("toko.list.help", { amount: fmtRp(total) }));
  return lines;
}

