// ulasan/components/BantuanDetail0024.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDetail0024(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.help'));
  lines.push(t("ulasan.footer.caption"));
  lines.push(t('ulasan.form.title'));
  lines.push(t("ulasan.error.subtitle", { amount: fmtRp(total) }));
  lines.push(t("ulasan.footer.title", { amount: fmtRp(total) }));
  lines.push(t('ulasan.banner.help'));
  return lines;
}

