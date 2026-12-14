// pengiriman/utils/BannerBantuan0287.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0287(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.cta', { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.footer.action'));
  lines.push(t('pengiriman.list.caption'));
  lines.push(t('pengiriman.banner.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.caption'));
  lines.push(t('pengiriman.summary.action'));
  return lines;
}

