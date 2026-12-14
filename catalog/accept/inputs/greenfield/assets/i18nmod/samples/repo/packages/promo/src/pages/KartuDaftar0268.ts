// promo/pages/KartuDaftar0268.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDaftar0268(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.subtitle'));
  lines.push(t('promo.footer.note'));
  lines.push(t("promo.header.notice", { amount: fmtRp(total) }));
  return lines;
}

