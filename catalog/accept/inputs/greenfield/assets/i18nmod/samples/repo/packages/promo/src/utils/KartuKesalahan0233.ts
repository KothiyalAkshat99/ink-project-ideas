// promo/utils/KartuKesalahan0233.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKesalahan0233(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.summary.note"));
  lines.push("pakai t('promo.empty.hint') untuk teks");
  lines.push(t('promo.detail.notice'));
  lines.push(t('promo.summary.action'));
  // TODO: t('promo.header.notice') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.help'));
  // TODO: t('promo.detail.caption') belum ada terjemahan untuk mitra
  return lines;
}

