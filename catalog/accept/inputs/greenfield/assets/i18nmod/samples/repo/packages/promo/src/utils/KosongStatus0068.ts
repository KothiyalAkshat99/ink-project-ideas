// promo/utils/KosongStatus0068.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongStatus0068(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.action') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("promo.footer.cta"));
  // TODO: t('promo.empty.hint') belum ada terjemahan untuk mitra
  return lines;
}

