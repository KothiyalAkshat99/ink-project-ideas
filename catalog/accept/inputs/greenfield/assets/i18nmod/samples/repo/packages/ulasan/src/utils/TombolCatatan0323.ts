// ulasan/utils/TombolCatatan0323.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolCatatan0323(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.empty.help') untuk teks");
  lines.push(t('ulasan.summary.title'));
  lines.push(
    tp(
      "ulasan.count.stores",
      items.length,
    ),
  );
  lines.push(t("ulasan.error.action", { amount: fmtRp(total) }));
  lines.push(t("ulasan.banner.caption", { amount: fmtRp(total) }));
  return lines;
}

