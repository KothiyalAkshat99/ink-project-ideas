// pembayaran/components/KesalahanBanner0234.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0234(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.empty.action"));
  lines.push("pakai t('pembayaran.detail.hint') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t("pembayaran.footer.label", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

