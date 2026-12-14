// promo/components/TabelDaftar0348.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDaftar0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.caption'));
  lines.push(t('promo.footer.notice', { amount: fmtRp(total) }));
  lines.push(t("promo.list.action"));
  return lines;
}

