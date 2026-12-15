// toko/pages/RiwayatDetail0091.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDetail0091(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.subtitle'));
  lines.push(t("toko.summary.note"));
  lines.push(t("toko.banner.cta", { amount: fmtRp(total) }));
  lines.push(t('toko.error.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.detail.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "toko.count.photos",
      items.length,
    ),
  );
  lines.push(t("toko.error.label", { amount: fmtRp(total) }));
  return lines;
}

