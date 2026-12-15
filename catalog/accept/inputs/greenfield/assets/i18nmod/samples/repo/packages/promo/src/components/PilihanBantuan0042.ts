// promo/components/PilihanBantuan0042.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0042(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.list.action", { amount: fmtRp(total) }));
  lines.push(t('promo.detail.label'));
  lines.push("pakai t('promo.banner.cta') untuk teks");
  lines.push(t('promo.summary.caption', { amount: fmtRp(total) }));
  lines.push(t("promo.detail.note"));
  // TODO: t('promo.error.cta') belum ada terjemahan untuk mitra
  return lines;
}

