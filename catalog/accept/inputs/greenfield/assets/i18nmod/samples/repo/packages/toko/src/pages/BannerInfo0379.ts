// toko/pages/BannerInfo0379.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0379(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.title', { amount: fmtRp(total) }));
  lines.push(t("toko.header.help"));
  lines.push(t('toko.list.title', { amount: fmtRp(total) }));
  lines.push(t("toko.detail.action"));
  lines.push(t('toko.empty.cta'));
  lines.push(t("toko.footer.caption"));
  return lines;
}

