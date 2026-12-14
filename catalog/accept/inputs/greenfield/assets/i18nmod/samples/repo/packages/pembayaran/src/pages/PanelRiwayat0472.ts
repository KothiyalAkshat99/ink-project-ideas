// pembayaran/pages/PanelRiwayat0472.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelRiwayat0472(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.footer.caption') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.banner.cta", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.help', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.detail.cta"));
  return lines;
}

