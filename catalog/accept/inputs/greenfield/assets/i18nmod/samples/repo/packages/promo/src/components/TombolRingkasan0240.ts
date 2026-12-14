// promo/components/TombolRingkasan0240.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRingkasan0240(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.empty.title", { amount: fmtRp(total) }));
  lines.push("pakai t('promo.footer.cta') untuk teks");
  // TODO: t('promo.summary.help') belum ada terjemahan untuk mitra
  // TODO: t('promo.dialog.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.header.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.banner.subtitle'));
  return lines;
}

