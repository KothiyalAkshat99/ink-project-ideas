// toko/utils/KosongBanner0101.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBanner0101(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  lines.push(t('toko.dialog.title'));
  lines.push("pakai t('toko.summary.subtitle') untuk teks");
  lines.push(t("toko.error.caption", { amount: fmtRp(total) }));
  return lines;
}

