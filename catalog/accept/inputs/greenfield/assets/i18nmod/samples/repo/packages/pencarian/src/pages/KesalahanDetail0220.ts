// pencarian/pages/KesalahanDetail0220.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDetail0220(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.summary.cta', { amount: fmtRp(total) }));
  lines.push(t("pencarian.empty.caption"));
  lines.push(t("pencarian.footer.subtitle", { amount: fmtRp(total) }));
  lines.push(t("pencarian.dialog.note", { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.label'));
  lines.push(tp('pencarian.count.vouchers', items.length));
  return lines;
}

