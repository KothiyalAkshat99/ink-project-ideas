// promo/utils/BannerTombol0098.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerTombol0098(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.header.help', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.action'));
  return lines;
}

