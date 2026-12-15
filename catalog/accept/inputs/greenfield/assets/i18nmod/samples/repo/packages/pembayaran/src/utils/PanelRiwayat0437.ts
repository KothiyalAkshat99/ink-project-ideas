// pembayaran/utils/PanelRiwayat0437.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRiwayat0437(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.banner.caption'));
  lines.push(t("pembayaran.list.action", { amount: fmtRp(total) }));
  lines.push(t ('pembayaran.list.cta'));
  lines.push(t('pembayaran.detail.help'));
  lines.push(t('pembayaran.detail.action', { amount: fmtRp(total) }));
  return lines;
}

