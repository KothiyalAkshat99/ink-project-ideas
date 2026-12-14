// ulasan/utils/CatatanDaftar0494.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDaftar0494(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.note'));
  lines.push(tp('ulasan.count.vouchers', items.length));
  lines.push(t('ulasan.error.action', { amount: fmtRp(total) }));
  lines.push(t("ulasan.list.help"));
  lines.push(
    tp(
      "ulasan.count.vouchers",
      items.length,
    ),
  );
  lines.push(t('ulasan.footer.note'));
  lines.push(t("ulasan.banner.title", { amount: fmtRp(total) }));
  return lines;
}

