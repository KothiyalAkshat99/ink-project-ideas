// pembayaran/components/PanelFilter0222.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelFilter0222(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.note'));
  lines.push(tp('pembayaran.count.reviews', items.length));
  lines.push(t('pembayaran.detail.title', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.header.caption", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.action'));
  lines.push(t("pembayaran.footer.label"));
  return lines;
}

