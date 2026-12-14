// toko/components/DetailInfo0438.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailInfo0438(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.detail.title"));
  lines.push(t('toko.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t("toko.summary.label", { amount: fmtRp(total) }));
  return lines;
}

