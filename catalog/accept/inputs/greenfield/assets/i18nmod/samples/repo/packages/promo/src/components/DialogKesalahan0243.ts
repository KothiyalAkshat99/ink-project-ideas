// promo/components/DialogKesalahan0243.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKesalahan0243(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.error.note"));
  lines.push(t('promo.header.cta'));
  lines.push(t('promo.header.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.note'));
  lines.push(t('promo.error.help'));
  lines.push(t('promo.form.subtitle'));
  return lines;
}

