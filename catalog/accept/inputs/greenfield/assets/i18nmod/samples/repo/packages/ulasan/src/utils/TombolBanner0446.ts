// ulasan/utils/TombolBanner0446.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBanner0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t("ulasan.dialog.help"));
  lines.push(t('ulasan.banner.help'));
  lines.push(t('ulasan.banner.title'));
  lines.push(t('ulasan.list.subtitle'));
  return lines;
}

