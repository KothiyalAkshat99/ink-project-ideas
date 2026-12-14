// ulasan/components/RingkasanStatus0426.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanStatus0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  lines.push(t("ulasan.dialog.help", { amount: fmtRp(total) }));
  lines.push("pakai t('ulasan.error.subtitle') untuk teks");
  lines.push(t('ulasan.footer.title'));
  lines.push(t('ulasan.error.caption'));
  lines.push(t("ulasan.summary.subtitle"));
  lines.push(t(`shipping.courier.${status}`));
  return lines;
}

