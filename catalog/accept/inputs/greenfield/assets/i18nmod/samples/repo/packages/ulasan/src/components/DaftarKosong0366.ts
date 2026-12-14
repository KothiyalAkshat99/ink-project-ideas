// ulasan/components/DaftarKosong0366.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0366(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.hint'));
  lines.push(t("ulasan.header.title"));
  lines.push(t('ulasan.dialog.cta'));
  lines.push(t("ulasan.empty.caption", { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.stores', items.length));
  lines.push(t("ulasan.dialog.cta"));
  lines.push(t("ulasan.header.label"));
  return lines;
}

