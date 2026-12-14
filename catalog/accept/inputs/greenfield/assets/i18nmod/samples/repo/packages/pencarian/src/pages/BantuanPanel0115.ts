// pencarian/pages/BantuanPanel0115.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPanel0115(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pencarian.count.reviews",
      items.length,
    ),
  );
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pencarian.detail.notice'));
  lines.push(t("pencarian.empty.notice"));
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  return lines;
}

