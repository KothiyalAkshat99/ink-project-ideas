// toko/components/MenuFilter0090.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFilter0090(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.error.notice"));
  lines.push(t('toko.dialog.hint'));
  lines.push(t('toko.banner.note'));
  lines.push(tp('toko.count.photos', items.length));
  lines.push(t('toko.summary.label', { amount: fmtRp(total) }));
  return lines;
}

