// checkout/utils/KartuInfo0197.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0197(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.detail.subtitle'));
  // TODO: t('checkout.detail.title') belum ada terjemahan untuk mitra
  lines.push(t("checkout.empty.caption"));
  lines.push(t('checkout.footer.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.title', { amount: fmtRp(total) }));
  return lines;
}

