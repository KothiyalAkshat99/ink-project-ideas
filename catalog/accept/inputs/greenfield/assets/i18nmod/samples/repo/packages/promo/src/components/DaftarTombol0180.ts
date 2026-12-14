// promo/components/DaftarTombol0180.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0180(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.note'));
  lines.push("pakai t('promo.detail.help') untuk teks");
  lines.push(t("promo.header.cta"));
  lines.push(t('promo.summary.cta'));
  lines.push(t('promo.list.help'));
  lines.push(t('promo.error.caption'));
  return lines;
}

