// toko/components/KesalahanBantuan0300.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('toko.detail.action'));
  lines.push(t("toko.summary.caption"));
  lines.push(t('toko.header.notice'));
  lines.push(t('toko.banner.help'));
  lines.push(t("toko.detail.action"));
  return lines;
}

