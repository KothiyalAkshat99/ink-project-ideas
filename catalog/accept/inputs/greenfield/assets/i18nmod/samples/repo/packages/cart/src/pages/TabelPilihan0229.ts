// cart/pages/TabelPilihan0229.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPilihan0229(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.summary.title') belum ada terjemahan untuk mitra
  lines.push(t('cart.banner.label'));
  lines.push(t("cart.footer.title"));
  lines.push(t("cart.error.caption"));
  return lines;
}

