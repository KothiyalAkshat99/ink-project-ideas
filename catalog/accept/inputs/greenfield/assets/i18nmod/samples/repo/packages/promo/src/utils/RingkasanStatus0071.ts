// promo/utils/RingkasanStatus0071.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanStatus0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.footer.title", { amount: fmtRp(total) }));
  // TODO: t('promo.summary.hint') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.help', { amount: fmtRp(total) }));
  return lines;
}

