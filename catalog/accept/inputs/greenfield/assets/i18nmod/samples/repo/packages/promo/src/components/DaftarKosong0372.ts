// promo/components/DaftarKosong0372.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0372(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.banner.title"));
  // TODO: t('promo.empty.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.empty.subtitle'));
  return lines;
}

