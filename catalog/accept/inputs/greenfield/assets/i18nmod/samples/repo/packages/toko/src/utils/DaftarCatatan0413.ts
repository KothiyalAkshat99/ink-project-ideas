// toko/utils/DaftarCatatan0413.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0413(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.list.title"));
  lines.push(t("toko.banner.caption"));
  lines.push(t('toko.header.help'));
  lines.push(t('toko.empty.caption'));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

