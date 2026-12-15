// promo/pages/DaftarDetail0121.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDetail0121(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.list.notice'));
  lines.push(t('promo.empty.hint', { amount: fmtRp(total) }));
  lines.push(t("promo.empty.help"));
  lines.push(t('promo.detail.help', { amount: fmtRp(total) }));
  lines.push(t('promo.banner.cta'));
  lines.push(t('promo.error.help'));
  lines.push("pakai t('promo.empty.label') untuk teks");
  return lines;
}

