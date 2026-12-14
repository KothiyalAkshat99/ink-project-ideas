// promo/components/InfoDialog0129.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDialog0129(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.notice'));
  lines.push(t("promo.error.help", { amount: fmtRp(total) }));
  // TODO: t('promo.form.notice') belum ada terjemahan untuk mitra
  return lines;
}

