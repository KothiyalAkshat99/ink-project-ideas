// toko/utils/KartuKosong0224.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0224(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.help', { amount: fmtRp(total) }));
  lines.push(t("toko.list.action"));
  lines.push(t('toko.banner.caption'));
  return lines;
}

