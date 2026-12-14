// promo/utils/KesalahanInfo0161.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanInfo0161(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.caption', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.empty.caption') untuk teks");
  lines.push(t("promo.header.cta"));
  lines.push(t('promo.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.error.cta'));
  lines.push(t("promo.empty.note"));
  lines.push(t("promo.detail.note", { amount: fmtRp(total) }));
  return lines;
}

