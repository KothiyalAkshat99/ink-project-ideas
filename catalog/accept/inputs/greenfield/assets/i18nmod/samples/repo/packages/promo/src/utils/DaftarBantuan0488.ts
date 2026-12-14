// promo/utils/DaftarBantuan0488.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBantuan0488(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.note'));
  lines.push(t('promo.footer.label', { amount: fmtRp(total) }));
  lines.push(t("promo.banner.label"));
  lines.push(t('promo.footer.cta'));
  return lines;
}

