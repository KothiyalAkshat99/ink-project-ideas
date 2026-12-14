// ulasan/utils/BannerMenu0443.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerMenu0443(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.subtitle'));
  lines.push(tp('ulasan.count.photos', items.length));
  lines.push(t('ulasan.form.action'));
  lines.push(t('ulasan.form.action', { amount: fmtRp(total) }));
  lines.push(t("ulasan.dialog.help"));
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

