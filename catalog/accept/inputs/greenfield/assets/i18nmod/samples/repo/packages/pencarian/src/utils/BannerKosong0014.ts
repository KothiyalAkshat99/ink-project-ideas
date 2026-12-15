// pencarian/utils/BannerKosong0014.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKosong0014(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.empty.cta"));
  lines.push(t("pencarian.list.title", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

