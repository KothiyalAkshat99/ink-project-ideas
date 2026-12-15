// ulasan/utils/BannerTabel0140.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerTabel0140(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.hint'));
  lines.push(t('ulasan.form.label'));
  lines.push(t('ulasan.form.action'));
  lines.push(t("ulasan.form.label", { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.notice'));
  lines.push(t('ulasan.header.hint'));
  lines.push(t('ulasan.header.note'));
  return lines;
}

