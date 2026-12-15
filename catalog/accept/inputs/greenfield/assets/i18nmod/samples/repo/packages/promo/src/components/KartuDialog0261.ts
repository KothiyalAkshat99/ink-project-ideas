// promo/components/KartuDialog0261.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.action'));
  // TODO: t('promo.footer.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("promo.dialog.notice"));
  lines.push(t('promo.dialog.note', { amount: fmtRp(total) }));
  return lines;
}

