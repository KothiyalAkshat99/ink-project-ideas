// toko/utils/KosongRingkasan0476.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongRingkasan0476(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.label', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.note'));
  lines.push(t('toko.error.note'));
  lines.push(t('toko.detail.caption'));
  lines.push("pakai t('toko.dialog.notice') untuk teks");
  lines.push(t("toko.footer.label", { amount: fmtRp(total) }));
  lines.push(
    tp(
      "toko.count.stores",
      items.length,
    ),
  );
  return lines;
}

