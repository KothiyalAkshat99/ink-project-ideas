// toko/pages/KesalahanInfo0085.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0085(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.header.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.caption'));
  lines.push(t('toko.header.hint'));
  lines.push(t('toko.empty.note', { amount: fmtRp(total) }));
  lines.push(t("toko.form.hint", { amount: fmtRp(total) }));
  return lines;
}

