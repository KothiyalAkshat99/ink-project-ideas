// toko/pages/FilterTombol0139.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTombol0139(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('toko.summary.action') belum ada terjemahan untuk mitra
  lines.push(tp('toko.count.vouchers', items.length));
  lines.push(t('toko.dialog.notice'));
  lines.push(t("toko.header.cta"));
  lines.push(t('toko.footer.hint'));
  lines.push(t("toko.detail.caption"));
  lines.push(t('toko.summary.label', { amount: fmtRp(total) }));
  return lines;
}

