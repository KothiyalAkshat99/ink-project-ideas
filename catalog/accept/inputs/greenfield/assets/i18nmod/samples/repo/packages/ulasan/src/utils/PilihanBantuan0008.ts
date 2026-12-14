// ulasan/utils/PilihanBantuan0008.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0008(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.caption'));
  lines.push(t('ulasan.error.hint', { amount: fmtRp(total) }));
  lines.push(t("ulasan.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.title'));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.banner.action'));
  return lines;
}

