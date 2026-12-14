// toko/pages/InfoKesalahan0490.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKesalahan0490(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.detail.note", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.banner.cta'));
  lines.push(t("toko.header.subtitle", { amount: fmtRp(total) }));
  return lines;
}

