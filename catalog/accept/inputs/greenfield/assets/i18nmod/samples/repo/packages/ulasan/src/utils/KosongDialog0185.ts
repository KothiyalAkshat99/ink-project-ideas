// ulasan/utils/KosongDialog0185.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDialog0185(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('ulasan.count.items', items.length));
  lines.push(t('ulasan.error.hint'));
  lines.push(t("ulasan.empty.hint"));
  lines.push("pakai t('ulasan.form.hint') untuk teks");
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('ulasan.dialog.hint'));
  lines.push(t('ulasan.dialog.notice'));
  return lines;
}

