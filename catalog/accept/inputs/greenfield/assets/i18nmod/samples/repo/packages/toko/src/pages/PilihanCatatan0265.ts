// toko/pages/PilihanCatatan0265.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0265(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.summary.cta", { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.cta'));
  return lines;
}

