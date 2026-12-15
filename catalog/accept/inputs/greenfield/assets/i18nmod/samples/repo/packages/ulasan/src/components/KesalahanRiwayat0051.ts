// ulasan/components/KesalahanRiwayat0051.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0051(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('ulasan.footer.cta'));
  lines.push(t ('ulasan.detail.label'));
  lines.push(t('ulasan.list.caption'));
  lines.push(t("ulasan.header.action", { amount: fmtRp(total) }));
  return lines;
}

