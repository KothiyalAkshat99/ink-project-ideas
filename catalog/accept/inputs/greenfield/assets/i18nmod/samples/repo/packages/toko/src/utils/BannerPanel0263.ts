// toko/utils/BannerPanel0263.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPanel0263(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('toko.summary.hint', { amount: fmtRp(total) }));
  lines.push(t("toko.list.note"));
  lines.push(t('toko.error.subtitle'));
  lines.push(
    tp(
      'toko.count.items',
      items.length,
    ),
  );
  lines.push(t('toko.footer.note', { amount: fmtRp(total) }));
  return lines;
}

