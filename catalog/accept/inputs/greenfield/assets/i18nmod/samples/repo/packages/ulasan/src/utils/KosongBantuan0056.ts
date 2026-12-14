// ulasan/utils/KosongBantuan0056.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBantuan0056(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.summary.hint') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.banner.action'));
  lines.push(t("ulasan.detail.notice", { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.title', { amount: fmtRp(total) }));
  lines.push(t("ulasan.dialog.note", { amount: fmtRp(total) }));
  lines.push(t("ulasan.error.note"));
  lines.push(t('ulasan.header.title'));
  return lines;
}

