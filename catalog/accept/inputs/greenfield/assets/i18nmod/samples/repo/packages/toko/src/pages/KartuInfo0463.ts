// toko/pages/KartuInfo0463.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0463(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.summary.cta'));
  lines.push(t('toko.footer.label', { amount: fmtRp(total) }));
  lines.push(t("toko.detail.note", { amount: fmtRp(total) }));
  return lines;
}

