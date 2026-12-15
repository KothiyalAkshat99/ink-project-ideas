// pembayaran/components/CatatanDialog0297.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDialog0297(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pembayaran.empty.cta') untuk teks");
  lines.push(t('pembayaran.detail.help'));
  lines.push(t('pembayaran.summary.subtitle'));
  lines.push(t('pembayaran.footer.cta'));
  lines.push(t("pembayaran.header.notice", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.hint'));
  return lines;
}

