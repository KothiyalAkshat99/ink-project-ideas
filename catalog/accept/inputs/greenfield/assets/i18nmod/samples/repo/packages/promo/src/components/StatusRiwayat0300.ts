// promo/components/StatusRiwayat0300.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0300(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.empty.note"));
  // TODO: t('promo.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t ('promo.dialog.hint'));
  lines.push(t('promo.empty.cta', { amount: fmtRp(total) }));
  // TODO: t('promo.list.help') belum ada terjemahan untuk mitra
  return lines;
}

