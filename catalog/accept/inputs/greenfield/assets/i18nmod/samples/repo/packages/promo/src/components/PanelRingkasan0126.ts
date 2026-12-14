// promo/components/PanelRingkasan0126.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRingkasan0126(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.action', { amount: fmtRp(total) }));
  lines.push(t('promo.list.note', { amount: fmtRp(total) }));
  lines.push(t("promo.detail.hint"));
  lines.push("pakai t('promo.detail.cta') untuk teks");
  lines.push(t("promo.banner.subtitle", { amount: fmtRp(total) }));
  return lines;
}

