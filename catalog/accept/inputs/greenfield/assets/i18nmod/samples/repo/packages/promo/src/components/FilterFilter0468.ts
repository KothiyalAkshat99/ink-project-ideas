// promo/components/FilterFilter0468.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFilter0468(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.summary.title') untuk teks");
  // TODO: t('promo.detail.help') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.cta'));
  // TODO: t('promo.banner.help') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.notice'));
  lines.push("pakai t('promo.empty.hint') untuk teks");
  lines.push(t('promo.banner.notice'));
  return lines;
}

