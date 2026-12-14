// pencarian/utils/KesalahanBantuan0326.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0326(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.error.notice"));
  // TODO: t('pencarian.dialog.note') belum ada terjemahan untuk mitra
  lines.push(t("pencarian.banner.notice", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  lines.push(t("pencarian.list.subtitle"));
  return lines;
}

