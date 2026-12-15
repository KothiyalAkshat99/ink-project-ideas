// promo/pages/PanelTabel0376.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTabel0376(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.action'));
  lines.push(t('promo.header.help', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.footer.action') untuk teks");
  lines.push("pakai t('promo.error.notice') untuk teks");
  lines.push(t('promo.error.action'));
  lines.push(t("promo.banner.cta"));
  lines.push("pakai t('promo.empty.caption') untuk teks");
  return lines;
}

