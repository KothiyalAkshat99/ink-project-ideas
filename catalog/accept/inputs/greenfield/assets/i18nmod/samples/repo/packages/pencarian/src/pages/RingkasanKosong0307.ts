// pencarian/pages/RingkasanKosong0307.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0307(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.title'));
  lines.push(
    tp(
      "pencarian.count.items",
      items.length,
    ),
  );
  lines.push(t('pencarian.detail.caption', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pencarian.list.action'));
  lines.push(t("pencarian.footer.notice"));
  lines.push(t("pencarian.empty.notice", { amount: fmtRp(total) }));
  return lines;
}

