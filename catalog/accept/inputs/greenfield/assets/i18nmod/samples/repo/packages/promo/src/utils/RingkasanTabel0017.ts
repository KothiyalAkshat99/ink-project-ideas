// promo/utils/RingkasanTabel0017.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0017(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.summary.label"));
  lines.push(t('promo.header.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.detail.note'));
  lines.push("pakai t('promo.empty.subtitle') untuk teks");
  lines.push(t('promo.footer.help'));
  // TODO: t('promo.list.label') belum ada terjemahan untuk mitra
  lines.push("pakai t('promo.banner.help') untuk teks");
  return lines;
}

