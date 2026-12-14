// toko/pages/BannerCatatan0211.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerCatatan0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t('toko.dialog.notice'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t("toko.empty.note"));
  lines.push(t("toko.form.caption", { amount: fmtRp(total) }));
  return lines;
}

