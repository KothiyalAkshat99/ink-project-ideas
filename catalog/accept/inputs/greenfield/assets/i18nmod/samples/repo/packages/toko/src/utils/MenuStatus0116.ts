// toko/utils/MenuStatus0116.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuStatus0116(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.list.label'));
  lines.push(t('toko.summary.subtitle'));
  lines.push(t("toko.banner.subtitle"));
  lines.push(t('toko.footer.hint'));
  lines.push(t('toko.error.subtitle'));
  return lines;
}

