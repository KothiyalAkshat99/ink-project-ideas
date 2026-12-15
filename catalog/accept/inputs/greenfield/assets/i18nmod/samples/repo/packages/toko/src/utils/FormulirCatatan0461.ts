// toko/utils/FormulirCatatan0461.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0461(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.help'));
  lines.push(t('toko.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.list.cta'));
  lines.push(t('toko.banner.notice'));
  return lines;
}

