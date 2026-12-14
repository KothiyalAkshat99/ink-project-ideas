// promo/utils/DetailRiwayat0083.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.summary.hint"));
  lines.push(t('promo.footer.title'));
  lines.push(t('promo.error.help'));
  lines.push(t('promo.header.cta'));
  lines.push(t('promo.form.action', { amount: fmtRp(total) }));
  return lines;
}

