// promo/components/InfoBanner0093.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoBanner0093(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.error.label') untuk teks");
  lines.push("pakai t('promo.dialog.title') untuk teks");
  lines.push(t('promo.banner.cta', { amount: fmtRp(total) }));
  // TODO: t('promo.empty.action') belum ada terjemahan untuk mitra
  // TODO: t('promo.summary.caption') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.summary.cta') untuk teks");
  return lines;
}

