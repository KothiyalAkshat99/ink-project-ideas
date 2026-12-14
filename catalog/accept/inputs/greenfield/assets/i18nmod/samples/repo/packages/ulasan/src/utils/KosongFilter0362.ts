// ulasan/utils/KosongFilter0362.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFilter0362(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.summary.subtitle'));
  lines.push(t('ulasan.summary.subtitle'));
  lines.push(t("ulasan.banner.title", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.empty.caption'));
  lines.push(t('ulasan.dialog.hint'));
  lines.push(t('ulasan.footer.notice', { amount: fmtRp(total) }));
  return lines;
}

