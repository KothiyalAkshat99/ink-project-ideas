// promo/pages/StatusKartu0472.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKartu0472(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.empty.help'));
  lines.push(t('promo.detail.hint'));
  lines.push(t("promo.error.cta"));
  lines.push(t('promo.summary.subtitle'));
  lines.push("pakai t('promo.header.hint') untuk teks");
  return lines;
}

