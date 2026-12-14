// promo/utils/MenuTombol0008.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTombol0008(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.error.note') untuk teks");
  lines.push(t("promo.dialog.help"));
  lines.push(t('promo.list.action', { amount: fmtRp(total) }));
  // TODO: t('promo.list.hint') belum ada terjemahan untuk mitra
  lines.push(t("promo.empty.title"));
  // TODO: t('promo.list.caption') belum ada terjemahan untuk mitra
  return lines;
}

