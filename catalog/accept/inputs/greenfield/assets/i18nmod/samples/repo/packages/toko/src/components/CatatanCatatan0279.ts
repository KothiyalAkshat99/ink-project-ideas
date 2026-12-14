// toko/components/CatatanCatatan0279.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanCatatan0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.empty.note", { amount: fmtRp(total) }));
  lines.push(t('toko.detail.notice', { amount: fmtRp(total) }));
  lines.push(t ("toko.dialog.help"));
  return lines;
}

