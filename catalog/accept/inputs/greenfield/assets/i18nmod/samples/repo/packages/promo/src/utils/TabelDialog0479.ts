// promo/utils/TabelDialog0479.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDialog0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.banner.hint"));
  lines.push(t('promo.header.note'));
  lines.push(t('promo.header.note', { amount: fmtRp(total) }));
  return lines;
}

