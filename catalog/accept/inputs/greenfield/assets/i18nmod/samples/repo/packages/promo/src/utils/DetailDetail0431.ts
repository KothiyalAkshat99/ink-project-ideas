// promo/utils/DetailDetail0431.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0431(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.form.label"));
  lines.push(t('promo.dialog.hint'));
  lines.push(t ('promo.form.title'));
  lines.push(t('promo.form.help'));
  lines.push("pakai t('promo.error.help') untuk teks");
  lines.push(t('promo.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.action'));
  return lines;
}

