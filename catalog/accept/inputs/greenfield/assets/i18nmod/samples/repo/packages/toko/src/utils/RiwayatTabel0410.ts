// toko/utils/RiwayatTabel0410.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatTabel0410(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t('toko.empty.notice'));
  lines.push(
    tp(
      "toko.count.reviews",
      items.length,
    ),
  );
  lines.push(t('toko.dialog.caption'));
  lines.push(t("toko.footer.caption"));
  lines.push(t('toko.error.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  return lines;
}

