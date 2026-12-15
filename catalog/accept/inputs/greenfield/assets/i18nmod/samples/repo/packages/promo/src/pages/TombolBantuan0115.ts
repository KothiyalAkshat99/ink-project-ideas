// promo/pages/TombolBantuan0115.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0115(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.title') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.banner.title') untuk teks");
  lines.push("pakai t('promo.banner.help') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t("promo.dialog.caption"));
  lines.push(t("promo.banner.cta"));
  return lines;
}

