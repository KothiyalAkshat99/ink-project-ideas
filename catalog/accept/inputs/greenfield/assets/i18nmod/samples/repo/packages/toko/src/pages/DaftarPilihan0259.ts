// toko/pages/DaftarPilihan0259.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPilihan0259(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("toko.count.photos", items.length));
  lines.push(t ('toko.header.caption'));
  lines.push(t("toko.detail.action"));
  lines.push(t("toko.list.title"));
  lines.push(t('toko.error.action'));
  lines.push(t('toko.error.action'));
  return lines;
}

