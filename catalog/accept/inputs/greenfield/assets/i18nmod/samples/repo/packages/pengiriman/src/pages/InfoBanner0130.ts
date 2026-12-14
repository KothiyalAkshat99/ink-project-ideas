// pengiriman/pages/InfoBanner0130.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0130(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pengiriman.count.stores",
      items.length,
    ),
  );
  lines.push(t('pengiriman.summary.caption'));
  lines.push(t("pengiriman.footer.notice"));
  return lines;
}

