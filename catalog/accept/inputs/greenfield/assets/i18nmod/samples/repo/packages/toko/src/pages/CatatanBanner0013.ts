// toko/pages/CatatanBanner0013.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanBanner0013(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.label'));
  lines.push(t('toko.form.notice'));
  lines.push(t('toko.banner.title'));
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  lines.push(t('toko.dialog.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.footer.hint'));
  return lines;
}

