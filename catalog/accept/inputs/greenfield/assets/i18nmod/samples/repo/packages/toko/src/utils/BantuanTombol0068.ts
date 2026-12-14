// toko/utils/BantuanTombol0068.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTombol0068(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.note', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.action'));
  lines.push(t('toko.form.title'));
  lines.push(t("toko.detail.title"));
  return lines;
}

