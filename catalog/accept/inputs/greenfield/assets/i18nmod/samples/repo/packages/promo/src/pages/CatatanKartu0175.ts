// promo/pages/CatatanKartu0175.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0175(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.title') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.note'));
  lines.push(t("promo.empty.hint"));
  lines.push(t('promo.header.notice'));
  // TODO: t('promo.empty.hint') belum ada terjemahan untuk mitra
  return lines;
}

