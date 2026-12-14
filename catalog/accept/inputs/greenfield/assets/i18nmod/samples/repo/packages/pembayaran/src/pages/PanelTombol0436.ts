// pembayaran/pages/PanelTombol0436.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTombol0436(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.footer.note", { amount: fmtRp(total) }));
  lines.push(t ("pembayaran.detail.label"));
  lines.push(t('pembayaran.empty.label'));
  lines.push(t('pembayaran.footer.notice'));
  return lines;
}

