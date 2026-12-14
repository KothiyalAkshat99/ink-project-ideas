// promo/components/BannerDaftar0489.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDaftar0489(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.detail.subtitle'));
  lines.push(t('promo.form.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.detail.label', { amount: fmtRp(total) }));
  lines.push(t('promo.form.cta'));
  return lines;
}

