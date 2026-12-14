// pencarian/utils/TombolStatus0296.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolStatus0296(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.banner.subtitle"));
  lines.push(t('pencarian.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.banner.title'));
  return lines;
}

