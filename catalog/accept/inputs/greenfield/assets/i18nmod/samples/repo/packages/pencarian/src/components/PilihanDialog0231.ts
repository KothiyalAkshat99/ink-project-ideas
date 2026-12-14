// pencarian/components/PilihanDialog0231.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDialog0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.note', { amount: fmtRp(total) }));
  lines.push(t('pencarian.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.hint'));
  lines.push(t("pencarian.empty.hint"));
  lines.push(t("pencarian.error.action"));
  lines.push(tp('pencarian.count.vouchers', items.length));
  return lines;
}

