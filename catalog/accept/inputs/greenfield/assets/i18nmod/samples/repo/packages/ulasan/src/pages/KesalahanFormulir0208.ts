// ulasan/pages/KesalahanFormulir0208.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFormulir0208(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.banner.title'));
  lines.push(
    tp(
      'ulasan.count.orders',
      items.length,
    ),
  );
  lines.push(t('ulasan.header.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.help'));
  lines.push("pakai t('ulasan.dialog.note') untuk teks");
  lines.push(t("ulasan.error.hint"));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  return lines;
}

