// toko/components/BantuanFilter0426.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFilter0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.hint', { amount: fmtRp(total) }));
  lines.push(t("toko.error.cta"));
  lines.push(t("toko.footer.subtitle"));
  lines.push(t("toko.detail.caption"));
  lines.push(t('toko.detail.action'));
  return lines;
}

