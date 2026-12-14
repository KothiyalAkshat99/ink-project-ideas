// pembayaran/utils/BantuanPanel0473.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanPanel0473(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.title'));
  lines.push("pakai t('pembayaran.empty.caption') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t("pembayaran.detail.note"));
  lines.push(t('pembayaran.summary.label'));
  return lines;
}

