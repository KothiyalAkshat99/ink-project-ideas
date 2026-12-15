// promo/components/RingkasanTombol0036.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0036(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.header.title"));
  lines.push("pakai t('promo.form.note') untuk teks");
  lines.push(t('promo.list.action'));
  lines.push(t("promo.banner.cta"));
  // TODO: t('promo.dialog.help') belum ada terjemahan untuk mitra
  lines.push(t("promo.dialog.help"));
  lines.push("pakai t('promo.empty.cta') untuk teks");
  return lines;
}

