// toko/components/TombolDaftar0303.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0303(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('toko.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t("toko.form.note"));
  lines.push(t('toko.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.header.cta'));
  return lines;
}

