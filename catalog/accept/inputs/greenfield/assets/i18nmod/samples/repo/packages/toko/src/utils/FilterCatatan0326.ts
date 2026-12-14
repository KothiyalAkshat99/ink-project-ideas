// toko/utils/FilterCatatan0326.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0326(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.list.action", { amount: fmtRp(total) }));
  lines.push(t('toko.banner.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.empty.title'));
  lines.push(t('toko.footer.title', { amount: fmtRp(total) }));
  lines.push(t ('toko.footer.label'));
  return lines;
}

