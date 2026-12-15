// promo/utils/RingkasanTombol0239.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0239(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.hint'));
  lines.push("pakai t('promo.summary.help') untuk teks");
  lines.push(t("promo.header.cta"));
  // TODO: t('promo.error.caption') belum ada terjemahan untuk mitra
  return lines;
}

