// promo/utils/DetailBantuan0191.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBantuan0191(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.hint'));
  lines.push(t("promo.footer.label", { amount: fmtRp(total) }));
  lines.push("pakai t('promo.empty.action') untuk teks");
  lines.push(t('promo.header.help'));
  // TODO: t('promo.banner.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.action', { amount: fmtRp(total) }));
  lines.push(t('promo.header.subtitle', { amount: fmtRp(total) }));
  return lines;
}

