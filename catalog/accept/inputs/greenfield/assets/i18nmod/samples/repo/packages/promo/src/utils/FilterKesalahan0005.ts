// promo/utils/FilterKesalahan0005.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKesalahan0005(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.note'));
  lines.push(t("promo.empty.note", { amount: fmtRp(total) }));
  lines.push(t('promo.list.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.header.notice'));
  return lines;
}

