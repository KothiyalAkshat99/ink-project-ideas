// toko/components/PilihanCatatan0210.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanCatatan0210(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.subtitle'));
  lines.push(t('toko.summary.note'));
  lines.push(tp('toko.count.items', items.length));
  lines.push(t('toko.empty.note'));
  lines.push(t("toko.empty.action"));
  return lines;
}

