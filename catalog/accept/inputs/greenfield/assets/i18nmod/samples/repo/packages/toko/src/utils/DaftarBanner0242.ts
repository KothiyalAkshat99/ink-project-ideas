// toko/utils/DaftarBanner0242.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBanner0242(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.header.action', { amount: fmtRp(total) }));
  lines.push(tp("toko.count.orders", items.length));
  lines.push(t('toko.banner.note', { amount: fmtRp(total) }));
  // TODO: t('toko.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(t("toko.dialog.notice", { amount: fmtRp(total) }));
  lines.push(t('toko.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.help', { amount: fmtRp(total) }));
  return lines;
}

