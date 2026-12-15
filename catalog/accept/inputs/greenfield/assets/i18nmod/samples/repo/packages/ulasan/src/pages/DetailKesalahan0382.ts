// ulasan/pages/DetailKesalahan0382.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKesalahan0382(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.note"));
  lines.push(t('ulasan.summary.label', { amount: fmtRp(total) }));
  lines.push(t("ulasan.error.notice"));
  lines.push(t('ulasan.error.notice'));
  // TODO: t('ulasan.detail.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'ulasan.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

